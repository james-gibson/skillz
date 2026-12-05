# Security policy

## Supported versions

The tip of `main` is the supported version. `skillz` is a single-owner tool
installed from a checkout, so there is no maintained release branch and no
back-port window.

## Reporting a vulnerability

Please use GitHub's private vulnerability reporting:

<https://github.com/james-gibson/skillz/security/advisories/new>

Do not open a public issue for a suspected vulnerability. Include:

- the commit you tested (`git rev-parse HEAD`);
- the platform and Python version;
- the smallest reproduction you can manage;
- what an attacker gains, and what they need first.

This is a one-maintainer project. Acknowledgement is best effort, normally
within seven days. There is no bug bounty.

Good-faith testing is welcome on a machine you own or are authorised to test.
Do not test against systems, networks or accounts that are not yours.

## Scope

In scope:

- `bin/skillz`, including adoption, hiring, archive, link and secret handling;
- `server/skillz_mcp.py`, including the loopback surface and signed border;
- `server/secrets_store.py`, the OS credential-store adapter;
- `ops/` templates and `ops/install.sh`, where they affect a local surface.

Out of scope:

- a local process or user that already has your OS account — the credential
  store protects data at rest, not a compromised session;
- a bind deliberately widened with `--allow-non-loopback` or a config changed
  to listen beyond loopback;
- third-party skills and hired sources — report those upstream;
- the optional lab binaries (`adhd`, `ocd-smoke-alarm`, `wan-ingress`) — report
  them to their own repositories.

## Secret handling

`skillz` stores no third-party credential today. The contract for the first one
is [`docs/SECRETS.md`](docs/SECRETS.md). In short:

- **Workflow keys default to the OS credential store.** `bin/skillz secret`
  uses macOS Keychain, Linux Secret Service or Windows Credential Manager. A
  plaintext file is an explicit `--backend file` fallback at mode `0600`, never
  an automatic downgrade.
- **Values do not travel in argv.** `set` reads a pipe or a no-echo prompt;
  there is deliberately no `--value` option. `get` is the only operation that
  prints a value; `list` prints names only.
- **Generated service credentials are runtime only.** The optional lab
  integration writes its ingress token and border key under `state/ops/`
  (gitignored, mode `600`, rotate by deleting and restarting). They are not
  reusable workflow keys.
- **Tracked files carry references, not values.** `secret_ref` names
  `env://KEY` or `keychain://NAME`; a registry that opts into references rejects
  a literal that looks like a credential.

The published repository has GitHub secret scanning and push protection
enabled as a backstop. That is not a substitute for not committing a key.
