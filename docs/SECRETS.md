# Secrets

`skillz` is custody for skills, not a secret manager. It has no third-party
credential today. This page is the contract for the first skill that needs one,
and the statement of what the tool does **not** protect.

## Three different things

| Class | Example | Where it lives |
| --- | --- | --- |
| **Workflow key** | a provider API token a skill uses at run time | the operating system's credential store, service `skillz` |
| **Generated service credential** | the optional ingress bearer token and border key | `state/ops/`, generated per install, mode `600` |
| **Reference** | `env://KEY`, `keychain://NAME`, `file://path` in a registry | the registry; the value stays out |

A skill may *name* a key. It must never contain one.

## Default: the operating system's store

`bin/skillz secret` is the supported way to put a workflow key on the machine.
It delegates to the store the OS already protects:

| Platform | Backend | Command |
| --- | --- | --- |
| macOS | Keychain | `security` |
| Linux | Secret Service (libsecret) | `secret-tool` |
| Windows | Credential Manager | PowerShell `PasswordVault` |

The default is `--backend auto`: the native store if one is available,
otherwise a refusal. It **never** writes a plaintext file silently.

A host with no credential store — a headless CI box, a container — must opt in
to the file fallback explicitly, per command or per environment:

```sh
bin/skillz secret set PROVIDER_API_KEY --backend file
SKILLZ_SECRET_BACKEND=file bin/skillz secret get PROVIDER_API_KEY
```

The fallback writes one file per key at `$SKILLZ_SECRET_HOME` (default
`~/.config/skillz`), directory `0700`, file `0600`. It refuses a symlink, a file
owned by another user, or group/other permission bits. It is not equivalent to
a keychain: any process that can read your home directory as you can read it.
An installed `secret-tool` with no running Secret Service is effectively no
store; that host needs the explicit file fallback.

`SKILLZ_SECRET_SERVICE` changes the service name (default `skillz`) if one
machine needs more than one namespace.

## Commands

```sh
# Pipe the value in — no --value option exists on purpose.
printf '%s' "$PROVIDER_API_KEY" | bin/skillz secret set PROVIDER_API_KEY

# Prompt twice without echo when stdin is a terminal.
bin/skillz secret set PROVIDER_API_KEY

# Exact bytes to stdout; nothing else is added.
bin/skillz secret get PROVIDER_API_KEY

# Names only, never a value. This is the set skillz has recorded; it is not a
# dump of every item in the whole keychain.
bin/skillz secret list
bin/skillz secret list --json

# Remove one key (non-zero if it was not there).
bin/skillz secret rm PROVIDER_API_KEY

# Which backend, and why it is unavailable if it is.
bin/skillz secret status
bin/skillz secret status --json
```

`set` reads stdin when it is not a terminal, and prompts without echo when it
is. A keychain value must be a single line. There is deliberately no `--value`
flag: a value in `argv` is visible to other local processes in `ps` and lands in
shell history. `get` is the only operation that returns a value; use it in a
pipe, not in a logged command.

## References

A registry that an editor or a skill reads may name a secret instead of holding
it:

```json
"QDRANT_API_KEY": {"secret_ref": "env://QDRANT_API_KEY"}
"WORKSPACE_KEY":  {"secret_ref": "keychain://WORKSPACE_KEY"}
```

- `env://NAME` — resolved from the process environment.
- `keychain://NAME` — resolved with `bin/skillz secret get NAME`.
- `file://path` — deliberately not resolved by the exporter; a file path is a
  location, not a custody decision.

A registry that opts into references rejects a literal that looks like a
credential and accepts the three reference forms. `export --resolve-secrets`
resolves `env://` and `keychain://`; unresolved references are omitted with a
warning, never written as an empty string.

## What skillz does not do

- It does not encrypt secrets itself. It delegates to the OS store; the file
  fallback has file permissions, not encryption.
- It does not protect against a process or user that already runs as you after
  the store is unlocked.
- It does not audit reads, rate-limit access, or keep a per-key access log.
- It does not scan every tracked file for secrets. `bin/skillz verify` checks
  frontmatter, hashes, links and citations — a clean `verify` is not a secret
  scan.
- It does not rotate a third-party key. Set it again and revoke the old one at
  the provider.
- It does not keep generated service credentials in the keychain. The optional
  ingress reads them from `state/ops/` at start because that is the config the
  binary consumes; they are per-install, local-only, and rotate by deleting
  `state/ops/secrets.env` and restarting.
- It does not protect a secret pasted into a skill, a manifest, a test fixture,
  a screenshot or a chat. Custody starts at the store.

## Rules

- Never commit a key, token, password or private key to `skills/`, `external/`,
  `external.lock.json`, `sources.lock.json`, `ops/`, docs or tests.
- Never put a workflow key in `state/`. `state/` is disposable runtime and is
  not a key store; the generated service credentials there are the one
  exception, and they are not reusable.
- Never put a value in a command argument or an `export TOKEN=...` line that
  will be recorded. Use `skillz secret set` and a pipe.
- Never copy a generated config with a credential into a tracked file.
- If a key is exposed: rotate it at the provider first, then remove it from
  history. Deleting the commit is not revocation, and history may already be
  copied.

## Enforcement

- `bin/skillz secret` is the only supported writer; `auto` refuses a missing
  keychain rather than downgrading to a file.
- A connection registry that opts into references rejects credential-shaped
  literals and unknown reference forms.
- `.gitignore` excludes `state/`, `cache/` and `.env`; that is hygiene, not a
  boundary.
- The published repository has GitHub secret scanning and push protection
  enabled as a backstop.
- `tests/test_secrets.py` covers the file mode, the symlink refusal, the
  keychain adapter, and the rule that a value never enters `argv`.
