#!/usr/bin/env python3
"""secrets_store — the OS credential store, for workflow keys.

`skillz` does not keep a secret store of its own. A workflow key belongs in the
operating system's credential store:

  macOS    Keychain, through `security`
  Linux    Secret Service, through `secret-tool` (libsecret)
  Windows  Credential Manager, through PowerShell's PasswordVault

The `file` backend is an explicit fallback for a host with no OS store. It
writes one file per key under `$SKILLZ_SECRET_HOME` (default
`~/.config/skillz`), directory `0700`, file `0600`. `auto` never selects it
silently: a missing keychain is a refusal, not a quiet downgrade.

Values are bytes. `get` is the only operation that returns one; `list` returns
names and never touches a value. The small index written for the keychain
backend holds names only.
"""

from __future__ import annotations

import json
import os
import platform
import re
import shutil
import stat
import subprocess
import sys
import tempfile
from pathlib import Path

NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$")
SERVICE_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")
DEFAULT_SERVICE = "skillz"
BACKENDS = ("auto", "keychain", "file")


class SecretError(RuntimeError):
    """A refusal: no store, no item, or a value that must not be stored."""


# --------------------------------------------------------------------- paths


def config_home() -> Path:
    override = os.environ.get("SKILLZ_SECRET_HOME")
    if override:
        return Path(override).expanduser()
    xdg = os.environ.get("XDG_CONFIG_HOME")
    base = Path(xdg).expanduser() if xdg else Path.home() / ".config"
    return base / "skillz"


def service() -> str:
    value = os.environ.get("SKILLZ_SECRET_SERVICE") or DEFAULT_SERVICE
    if not SERVICE_RE.match(value):
        raise SecretError("secret service name %r is not a valid identifier" % value)
    return value


def validate_name(name: str) -> str:
    if not name or not NAME_RE.match(name):
        raise SecretError(
            "secret name %r is not a valid identifier "
            "(expected [A-Za-z0-9][A-Za-z0-9._-]{0,127})" % (name or "")
        )
    return name


def _chmod(path: Path, mode: int) -> None:
    try:
        os.chmod(path, mode)
    except (OSError, NotImplementedError):
        if os.name != "nt":
            raise


def _mkdir_private(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)
    _chmod(path, 0o700)


def _atomic_write(path: Path, data: bytes, mode: int = 0o600) -> None:
    _mkdir_private(path.parent)
    fd, tmp = tempfile.mkstemp(prefix=".tmp-", dir=str(path.parent))
    try:
        if hasattr(os, "fchmod"):
            os.fchmod(fd, mode)
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, path)
        _chmod(path, mode)
    finally:
        try:
            os.unlink(tmp)
        except FileNotFoundError:
            pass


# ------------------------------------------------------------------ keychain


def keychain_command():
    """Return (kind, executable) for the native store, or None."""
    system = platform.system()
    if system == "Darwin":
        exe = shutil.which("security")
        return ("macos", exe) if exe else None
    if system == "Linux":
        exe = shutil.which("secret-tool")
        return ("linux", exe) if exe else None
    if system == "Windows":
        exe = shutil.which("powershell") or shutil.which("pwsh")
        return ("windows", exe) if exe else None
    return None


def keychain_available() -> bool:
    return keychain_command() is not None


def _run(argv, data=None, env=None, timeout=60):
    try:
        return subprocess.run(
            argv,
            input=data,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=env,
            timeout=timeout,
            check=False,
        )
    except FileNotFoundError:
        raise SecretError("credential-store command not found: %s" % argv[0])
    except subprocess.TimeoutExpired:
        raise SecretError("credential-store command timed out: %s" % argv[0])


# --------------------------------------------------------- name-only index


def _index_path() -> Path:
    return config_home() / "secrets.index.json"


def _read_index() -> dict:
    try:
        data = json.loads(_index_path().read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        data = {}
    if not isinstance(data, dict):
        data = {}
    services = data.get("services")
    if not isinstance(services, dict):
        services = {}
    clean = {}
    for name, keys in services.items():
        if isinstance(keys, list):
            clean[name] = sorted({k for k in keys if isinstance(k, str) and NAME_RE.match(k)})
    return {"schema": 1, "services": clean}


def _write_index(data: dict) -> None:
    payload = json.dumps(data, indent=2, sort_keys=True).encode("utf-8") + b"\n"
    _atomic_write(_index_path(), payload)


def remember(name: str, service_name: str | None = None) -> None:
    validate_name(name)
    data = _read_index()
    keys = set(data["services"].get(service_name or service(), []))
    keys.add(name)
    data["services"][service_name or service()] = sorted(keys)
    _write_index(data)


def forget(name: str, service_name: str | None = None) -> None:
    data = _read_index()
    key = service_name or service()
    keys = set(data["services"].get(key, []))
    keys.discard(name)
    if keys:
        data["services"][key] = sorted(keys)
    else:
        data["services"].pop(key, None)
    _write_index(data)


def remembered(service_name: str | None = None) -> list[str]:
    return list(_read_index()["services"].get(service_name or service(), []))


# ------------------------------------------------------------------ backends


class KeychainBackend:
    name = "keychain"

    def __init__(self, service_name: str | None = None):
        found = keychain_command()
        if not found:
            raise SecretError(
                "no OS credential store found; skillz does not fall back to a "
                "plaintext file silently (use --backend file to opt in)"
            )
        self.kind, self.exe = found
        self.service = service_name or service()

    def describe(self) -> str:
        labels = {
            "macos": "macOS Keychain",
            "linux": "Secret Service",
            "windows": "Windows Credential Manager",
        }
        return "%s (service %s)" % (labels[self.kind], self.service)

    # macOS -----------------------------------------------------------
    def _mac_set(self, name: str, secret: bytes) -> None:
        if b"\n" in secret or b"\r" in secret or b"\0" in secret:
            raise SecretError("a workflow key must be a single line")
        # `security` prompts twice when -w is last; feeding both lines keeps the
        # value out of argv, where another local process could read it.
        proc = _run(
            [self.exe, "add-generic-password", "-s", self.service, "-a", name, "-U", "-w"],
            secret + b"\n" + secret + b"\n",
        )
        if proc.returncode != 0:
            raise SecretError("macOS Keychain refused the item (exit %d)" % proc.returncode)

    def _mac_get(self, name: str) -> bytes:
        proc = _run(
            [self.exe, "find-generic-password", "-s", self.service, "-a", name, "-w"]
        )
        if proc.returncode != 0:
            raise SecretError("no keychain item %r in service %r" % (name, self.service))
        value = proc.stdout
        if value.endswith(b"\n"):
            value = value[:-1]
        return value

    def _mac_rm(self, name: str) -> bool:
        proc = _run(
            [self.exe, "delete-generic-password", "-s", self.service, "-a", name]
        )
        return proc.returncode == 0

    # Linux -----------------------------------------------------------
    def _linux_set(self, name: str, secret: bytes) -> None:
        proc = _run(
            [
                self.exe,
                "store",
                "--label=%s: %s" % (self.service, name),
                "service",
                self.service,
                "account",
                name,
            ],
            secret,
        )
        if proc.returncode != 0:
            raise SecretError("Secret Service refused the item (exit %d)" % proc.returncode)

    def _linux_get(self, name: str) -> bytes:
        proc = _run(
            [self.exe, "lookup", "service", self.service, "account", name]
        )
        if proc.returncode != 0:
            raise SecretError("no Secret Service item %r in service %r" % (name, self.service))
        return proc.stdout

    def _linux_rm(self, name: str) -> bool:
        proc = _run([self.exe, "clear", "service", self.service, "account", name])
        return proc.returncode == 0

    # Windows ---------------------------------------------------------
    def _windows(self, script: str, name: str, data=None) -> subprocess.CompletedProcess:
        env = os.environ.copy()
        env["SKILLZ_SECRET_SERVICE"] = self.service
        env["SKILLZ_SECRET_ACCOUNT"] = name
        return _run(
            [self.exe, "-NoProfile", "-NonInteractive", "-Command", script],
            data,
            env,
        )

    def _win_set(self, name: str, secret: bytes) -> None:
        try:
            text = secret.decode("utf-8")
        except UnicodeDecodeError:
            raise SecretError("a Windows workflow key must be UTF-8 text")
        script = r"""
$ErrorActionPreference = 'Stop'
[Windows.Security.Credentials.PasswordVault,Windows.Security.Credentials,ContentType=WindowsRuntime] | Out-Null
$service = $env:SKILLZ_SECRET_SERVICE
$account = $env:SKILLZ_SECRET_ACCOUNT
$secret = [Console]::In.ReadToEnd()
$vault = New-Object Windows.Security.Credentials.PasswordVault
try {
  $old = $vault.Retrieve($service, $account)
  foreach ($c in $old) { $vault.Remove($c) }
} catch { }
$cred = New-Object Windows.Security.Credentials.PasswordCredential -ArgumentList $service, $account, $secret
$vault.Add($cred)
"""
        proc = self._windows(script, name, text.encode("utf-8"))
        if proc.returncode != 0:
            raise SecretError("Windows Credential Manager refused the item")

    def _win_get(self, name: str) -> bytes:
        script = r"""
$ErrorActionPreference = 'Stop'
[Windows.Security.Credentials.PasswordVault,Windows.Security.Credentials,ContentType=WindowsRuntime] | Out-Null
$service = $env:SKILLZ_SECRET_SERVICE
$account = $env:SKILLZ_SECRET_ACCOUNT
$vault = New-Object Windows.Security.Credentials.PasswordVault
$cred = $vault.Retrieve($service, $account) | Select-Object -First 1
if ($null -eq $cred) { exit 1 }
[Console]::Out.Write($cred.Password)
"""
        proc = self._windows(script, name)
        if proc.returncode != 0:
            raise SecretError(
                "no Credential Manager item %r in service %r" % (name, self.service)
            )
        return proc.stdout

    def _win_rm(self, name: str) -> bool:
        script = r"""
$ErrorActionPreference = 'Stop'
[Windows.Security.Credentials.PasswordVault,Windows.Security.Credentials,ContentType=WindowsRuntime] | Out-Null
$service = $env:SKILLZ_SECRET_SERVICE
$account = $env:SKILLZ_SECRET_ACCOUNT
$vault = New-Object Windows.Security.Credentials.PasswordVault
try {
  $creds = $vault.Retrieve($service, $account)
  foreach ($c in $creds) { $vault.Remove($c) }
  exit 0
} catch { exit 1 }
"""
        return self._windows(script, name).returncode == 0

    # dispatch --------------------------------------------------------
    def set(self, name: str, secret: bytes) -> None:
        validate_name(name)
        if not secret:
            raise SecretError("refusing to store an empty secret")
        if self.kind == "macos":
            self._mac_set(name, secret)
        elif self.kind == "linux":
            self._linux_set(name, secret)
        else:
            self._win_set(name, secret)

    def get(self, name: str) -> bytes:
        validate_name(name)
        if self.kind == "macos":
            return self._mac_get(name)
        if self.kind == "linux":
            return self._linux_get(name)
        return self._win_get(name)

    def rm(self, name: str) -> bool:
        validate_name(name)
        if self.kind == "macos":
            return self._mac_rm(name)
        if self.kind == "linux":
            return self._linux_rm(name)
        return self._win_rm(name)

    def names(self) -> list[str]:
        return sorted(remembered(self.service))


class FileBackend:
    name = "file"

    def directory(self) -> Path:
        return config_home() / "secrets"

    def describe(self) -> str:
        return "explicit file fallback (0600) at %s" % self.directory()

    def _path(self, name: str) -> Path:
        validate_name(name)
        return self.directory() / name

    def set(self, name: str, secret: bytes) -> None:
        if not secret:
            raise SecretError("refusing to store an empty secret")
        _mkdir_private(config_home())
        _atomic_write(self._path(name), secret, 0o600)

    def get(self, name: str) -> bytes:
        path = self._path(name)
        try:
            info = path.lstat()
        except FileNotFoundError:
            raise SecretError("no secret %r in %s" % (name, self.directory()))
        if stat.S_ISLNK(info.st_mode):
            raise SecretError("refusing a symlinked secret: %s" % path)
        if not stat.S_ISREG(info.st_mode):
            raise SecretError("refusing a non-regular secret: %s" % path)
        if os.name != "nt":
            if info.st_uid != os.getuid():
                raise SecretError("secret %s is not owned by this user" % path)
            if stat.S_IMODE(info.st_mode) & 0o077:
                raise SecretError(
                    "secret %s has mode %o; run: chmod 600 %s"
                    % (path, stat.S_IMODE(info.st_mode), path)
                )
        return path.read_bytes()

    def rm(self, name: str) -> bool:
        try:
            self._path(name).unlink()
            return True
        except FileNotFoundError:
            return False

    def names(self) -> list[str]:
        directory = self.directory()
        if not directory.is_dir():
            return []
        names = []
        for entry in directory.iterdir():
            if entry.is_file() and not entry.is_symlink() and NAME_RE.match(entry.name):
                names.append(entry.name)
        return sorted(names)


# ---------------------------------------------------------------- selection


def resolve_backend(requested: str | None = None):
    choice = (requested or os.environ.get("SKILLZ_SECRET_BACKEND") or "auto").lower()
    if choice not in BACKENDS:
        raise SecretError("unknown secret backend %r (choose auto, keychain or file)" % choice)
    if choice == "auto":
        if keychain_available():
            return KeychainBackend()
        raise SecretError(
            "no OS credential store found on this host; skillz will not fall back "
            "to a plaintext file silently. Use --backend file only if this host "
            "has no keychain, or set SKILLZ_SECRET_BACKEND=file deliberately."
        )
    if choice == "keychain":
        return KeychainBackend()
    return FileBackend()


def status() -> dict:
    requested = (os.environ.get("SKILLZ_SECRET_BACKEND") or "auto").lower()
    data = {
        "service": service(),
        "requested": requested,
        "backend": "none",
        "available": False,
        "store": None,
        "file_fallback": str(FileBackend().directory()),
        "error": None,
    }
    try:
        backend = resolve_backend(requested)
    except SecretError as exc:
        data["error"] = str(exc)
        if requested == "file":
            data["backend"] = "file"
            data["store"] = FileBackend().describe()
        return data
    data["backend"] = backend.name
    data["available"] = True
    data["store"] = backend.describe()
    return data
