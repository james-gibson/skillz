# Agent contract — skillz

This repository is the canonical owner of your machine's skills. Agents may read
it freely and may write through the CLI. The rules below keep the tiers honest.

The `ops/` directory is optional lab integration. The core CLI and MCP server do
not import it; do not make the core depend on it.

## Before editing

1. Read [`CONVENTIONS.md`](CONVENTIONS.md).
2. Run `bin/skillz verify` and `bin/skillz status` to see the current state.
3. If the task is about an existing skill, read its `SKILL.md` and `skill.json`
   before changing either.

## Where things go

| You are doing this | Write here | Never write here |
| --- | --- | --- |
| Adding or editing a usable skill | `skills/<name>/` | `cache/`, `state/` |
| Retiring a skill | `archive/<name>/<date>/` via `bin/skillz archive` | by hand |
| Recording an external file | `external.lock.json` via `bin/skillz external add` | a prose-only URL |
| Fetching a URL for a skill | `cache/external/` | `skills/` |
| Runtime config, pids, logs | `state/` | tracked files |
| A workflow key | the OS credential store via `bin/skillz secret set NAME` | tracked files, `state/`, skill manifests, logs |

**`cache/` is disposable.** If losing a file would lose knowledge, it does not
belong in `cache/`. **`state/` is runtime.** If a value is needed after a reboot,
it belongs in a tracked config template, not in `state/`. A workflow key is not
runtime config: it belongs in the OS credential store, never in either place.

## After editing an active skill

```sh
bin/skillz verify
bin/skillz seal <name>      # only after an intentional content change
bin/skillz catalog
```

`verify` must pass. `seal` updates the tree hash and file map in `skill.json`;
running it without a content change is a no-op.

## Mutating operations

The MCP surface is read-only on purpose. Use the CLI for writes:

```sh
bin/skillz adopt <path> [--move --link]
bin/skillz archive <name> --reason "..."
bin/skillz restore <name>
bin/skillz external add|fetch|verify
bin/skillz link|unlink
bin/skillz gc
```

Do not edit `archive/` in place. To change a retired skill, restore it, edit it,
seal it, and archive it again. The archive is history; rewriting it destroys the
only record of what was retired.

## Hired skills

A hired skill is canon with a cited source. Its pin lives in
`sources.lock.json`; its `skill.json` carries the same repository, commit, path
and license. An expert is a group of hired skills: `hire --all` imports the set,
and `sync --check` resolves the repository/ref once for the group. The router
(`ask-matt` in the worked example) is a member, not a special case.

- Run `./bin/skillz sync --check` before editing a hired skill.
- `./bin/skillz sync --update <name>` replaces the vendored tree with the
  upstream commit and reseals it. Local edits are lost; do not use it on a
  deliberate fork.
- To fork a hired skill, remove its entry from `sources.lock.json` and treat the
  copy as authored; record why in the commit.
- The optional `skillz-sync` alarm target requires `sync/current`. A drift is a
  yellow light, not a suggestion to hand-edit the pin.

## External files

- Record every non-trivial external dependency with `skillz external add`.
- Prefer `--retention referenced` for URLs and large files; the cache can
  rebuild them. Use `--retention owned` only for bytes that must survive without
  the network.
- Never commit secrets, tokens, or private keys into `skills/`, `external/`,
  `external.lock.json`, `ops/`, docs or tests. Use `bin/skillz secret set NAME`:
  the OS credential store is the default. `state/` is not a workflow-key store.
- `skillz external verify` must pass before an archive operation.

## Secrets

- A workflow key goes to the operating system's credential store:
  `bin/skillz secret set NAME` (macOS Keychain, Linux Secret Service, Windows
  Credential Manager). Read it with `bin/skillz secret get NAME`; list names with
  `bin/skillz secret list`.
- `bin/skillz secret` reads stdin or a no-echo prompt. There is no `--value`:
  a value in argv is visible in `ps` and lands in shell history.
- `auto` refuses when no OS store exists. `--backend file` is an explicit `0600`
  fallback for a headless host, not a default and not a portable choice.
- A skill, manifest or doc names a reference (`env://KEY`, `keychain://NAME`),
  never a value.
- The generated service credentials in `state/ops/` are ingress material, not
  workflow keys. See [`docs/SECRETS.md`](docs/SECRETS.md) for what is and is not
  protected.
- The published repository has GitHub secret scanning and push protection as a
  backstop. A clean `bin/skillz verify` is not a secret scan.

## Serving and exposing

- `bin/skillz serve` binds loopback. Do not pass `--allow-non-loopback` unless a
  real auth gateway is in front of it and the user asked for that exposure.
- The WAN ingress is the public boundary. Its agreement, token and border key
  are generated under `state/ops/` (mode `600`); the tracked templates contain
  placeholders only. They are service credentials for this install, not
  reusable workflow keys.
- After changing `ops/`, run `ops/install.sh doctor`. A signed border probe must
  succeed and an unsigned probe must be refused.

## Reporting

Use `bin/skillz status --json` for machine-readable state. Use
`bin/skillz catalog` to refresh the human index after any tier change.
