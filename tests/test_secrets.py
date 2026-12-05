"""Workflow keys: the OS store by default, a 0600 file only by explicit choice."""

from __future__ import annotations

import importlib.util
import os
import stat
import subprocess
import sys
import tempfile
import unittest
from importlib.machinery import SourceFileLoader
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOADER = SourceFileLoader("secrets_store", str(ROOT / "server" / "secrets_store.py"))
SPEC = importlib.util.spec_from_loader("secrets_store", LOADER)
store = importlib.util.module_from_spec(SPEC)
LOADER.exec_module(store)


class SecretTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name) / "home"
        self.saved = {k: os.environ.get(k) for k in
                      ("SKILLZ_SECRET_HOME", "SKILLZ_SECRET_BACKEND", "PATH")}
        os.environ["SKILLZ_SECRET_HOME"] = str(self.home)
        os.environ.pop("SKILLZ_SECRET_BACKEND", None)

    def tearDown(self):
        for key, value in self.saved.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value
        self.tmp.cleanup()

    def file_backend(self):
        os.environ["SKILLZ_SECRET_BACKEND"] = "file"
        return store.resolve_backend()


class FileBackendTest(SecretTest):
    def test_round_trip_is_0600(self):
        backend = self.file_backend()
        backend.set("PROVIDER_API_KEY", b"s3cret-value")
        self.assertEqual(backend.get("PROVIDER_API_KEY"), b"s3cret-value")
        path = self.home / "secrets" / "PROVIDER_API_KEY"
        self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o600)
        self.assertEqual(stat.S_IMODE((self.home / "secrets").stat().st_mode), 0o700)

    def test_list_returns_names_not_values(self):
        backend = self.file_backend()
        backend.set("B_KEY", b"second")
        backend.set("A_KEY", b"first")
        self.assertEqual(backend.names(), ["A_KEY", "B_KEY"])
        self.assertNotIn(b"first", b"\n".join(
            name.encode() for name in backend.names()))

    def test_missing_key_is_an_error(self):
        with self.assertRaises(store.SecretError):
            self.file_backend().get("ABSENT")

    def test_loose_mode_is_refused(self):
        backend = self.file_backend()
        backend.set("KEY", b"value")
        path = self.home / "secrets" / "KEY"
        os.chmod(path, 0o644)
        with self.assertRaisesRegex(store.SecretError, "chmod 600"):
            backend.get("KEY")

    def test_symlink_is_refused(self):
        backend = self.file_backend()
        (self.home / "secrets").mkdir(parents=True)
        target = self.home / "elsewhere"
        target.write_bytes(b"value")
        os.symlink(target, self.home / "secrets" / "LINKED")
        with self.assertRaisesRegex(store.SecretError, "symlink"):
            backend.get("LINKED")

    def test_empty_secret_is_refused(self):
        with self.assertRaises(store.SecretError):
            self.file_backend().set("EMPTY", b"")


class BackendChoiceTest(SecretTest):
    def test_auto_refuses_a_silent_file_fallback(self):
        os.environ["PATH"] = str(Path(self.tmp.name) / "empty")
        with self.assertRaisesRegex(store.SecretError, "will not fall back"):
            store.resolve_backend("auto")
        self.assertFalse((self.home / "secrets").exists())

    def test_file_is_available_when_named(self):
        os.environ["PATH"] = str(Path(self.tmp.name) / "empty")
        backend = store.resolve_backend("file")
        backend.set("KEY", b"value")
        self.assertEqual(backend.get("KEY"), b"value")

    def test_status_reports_without_raising(self):
        os.environ["PATH"] = str(Path(self.tmp.name) / "empty")
        info = store.status()
        self.assertFalse(info["available"])
        self.assertIn("will not fall back", info["error"])


FAKE_SECURITY = r'''#!/usr/bin/env python3
import os, sys
from pathlib import Path

store = Path(os.environ["FAKE_KEYCHAIN"])
Path(os.environ["FAKE_ARGV"]).write_text(" ".join(sys.argv[1:]))
argv = sys.argv[1:]
if not argv:
    sys.exit(2)
action, rest = argv[0], argv[1:]

def opt(name):
    return rest[rest.index(name) + 1]

if action == "add-generic-password":
    data = sys.stdin.buffer.read().split(b"\n")
    store.write_bytes(data[0])
elif action == "find-generic-password":
    if not store.exists():
        sys.exit(44)
    sys.stdout.buffer.write(store.read_bytes() + b"\n")
elif action == "delete-generic-password":
    if not store.exists():
        sys.exit(44)
    store.unlink()
else:
    sys.exit(2)
'''


class KeychainTest(SecretTest):
    def setUp(self):
        super().setUp()
        if store.keychain_command() is None or store.keychain_command()[0] != "macos":
            self.skipTest("a fake macOS `security` is used for this test")
        self.bin = Path(self.tmp.name) / "bin"
        self.bin.mkdir()
        self.fake = self.bin / "security"
        self.fake.write_text(FAKE_SECURITY)
        self.fake.chmod(0o755)
        self.store_file = Path(self.tmp.name) / "keychain.bin"
        self.argv_file = Path(self.tmp.name) / "argv.txt"
        os.environ["FAKE_KEYCHAIN"] = str(self.store_file)
        os.environ["FAKE_ARGV"] = str(self.argv_file)
        os.environ["PATH"] = str(self.bin) + os.pathsep + self.saved["PATH"]
        os.environ["SKILLZ_SECRET_BACKEND"] = "keychain"

    def test_round_trip_keeps_the_value_out_of_argv(self):
        backend = store.resolve_backend()
        backend.set("PROVIDER_API_KEY", b"s3cret-value")
        self.assertEqual(backend.get("PROVIDER_API_KEY"), b"s3cret-value")
        self.assertNotIn("s3cret-value", self.argv_file.read_text())
        self.assertTrue(backend.rm("PROVIDER_API_KEY"))
        self.assertFalse(self.store_file.exists())

    def test_the_index_holds_names_only(self):
        backend = store.resolve_backend()
        backend.set("KEY", b"s3cret")
        store.remember("KEY", backend.service)
        index = (self.home / "secrets.index.json").read_text()
        self.assertIn("KEY", index)
        self.assertNotIn("s3cret", index)
        self.assertEqual(stat.S_IMODE((self.home / "secrets.index.json").stat().st_mode), 0o600)
        self.assertEqual(backend.names(), ["KEY"])


class CliTest(SecretTest):
    def run_cli(self, *args, input_bytes=None):
        env = os.environ.copy()
        env["SKILLZ_SECRET_HOME"] = str(self.home)
        env["SKILLZ_SECRET_BACKEND"] = "file"
        return subprocess.run(
            [sys.executable, str(ROOT / "bin" / "skillz"), "secret", *args],
            input=input_bytes,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=env,
            check=False,
        )

    def test_set_get_list_rm(self):
        proc = self.run_cli("set", "CLI_KEY", input_bytes=b"cli-secret\n")
        self.assertEqual(proc.returncode, 0, proc.stderr.decode())
        proc = self.run_cli("get", "CLI_KEY")
        self.assertEqual(proc.returncode, 0)
        self.assertEqual(proc.stdout, b"cli-secret")
        proc = self.run_cli("list")
        self.assertIn(b"CLI_KEY", proc.stdout)
        self.assertNotIn(b"cli-secret", proc.stdout)
        proc = self.run_cli("rm", "CLI_KEY")
        self.assertEqual(proc.returncode, 0)
        self.assertNotEqual(self.run_cli("get", "CLI_KEY").returncode, 0)

    def test_empty_stdin_is_refused(self):
        proc = self.run_cli("set", "EMPTY", input_bytes=b"\n")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn(b"empty", proc.stderr)


if __name__ == "__main__":
    unittest.main()
