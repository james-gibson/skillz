# Conventions

## Skill names

- Lowercase, `a-z0-9`, then `a-z0-9._-`; 1–64 characters.
- The directory name is the skill name. `SKILL.md` frontmatter `name:` must match.
- A name is unique across active and archived tiers. Restoring a name that is
  already active is refused; archive under a new name or resolve the collision.

## `SKILL.md`

```yaml
---
name: shieldcn-badges
description: >-
  Use when creating README badges...
---
```

`name` and `description` are required. The description says **when** to use the
skill, not only what it is. Body content is free-form.

## `skill.json`

Every active skill has one, written by `skillz adopt` or `skillz seal`:

```json
{
  "schema": 1,
  "name": "pouf",
  "description": "...",
  "tier": "active",
  "adopted_at": "2026-11-21T21:00:00Z",
  "sealed_at": "2026-11-21T21:00:00Z",
  "source": {
    "type": "path | git | url | authored",
    "location": "~/.agents/skills/pouf",
    "ref": null,
    "license": null
  },
  "tags": [],
  "tree_hash": "sha256:...",
  "files": { "SKILL.md": "sha256:...", "references/x.md": "sha256:..." },
  "external": []
}
```

- `tree_hash` is canonical: SHA-256 over `relpath NUL filedigest LF` for every
  regular file, sorted by path, excluding `skill.json` and junk (`.git`,
  `__pycache__`, `.DS_Store`, `*.pyc`).
- `files` is the per-file map used to explain a drift.
- `external` is a list of IDs from `external.lock.json`.
- `seal` is the only writer of `tree_hash`/`files` after adoption.

## Adoption from a tracked repository

If the source skill is tracked by another git repository, `skillz adopt` copies
it and leaves the source in place. The canonical copy is then a **fork**:
`skillz inventory` reports the repo copy as `drift` when it changes. Merge the
change deliberately, run `skillz seal <name>`, and do not silently overwrite
either side. Untracked sources may be moved and linked back, which is the
one-copy model used for the global skills.

## Hired sources

A skill may be vendored from another repository and still be canon.
`sources.lock.json` is the pin ledger:

```json
{
  "schema": 1,
  "sources": {
    "mattpocock/skills/code-review": {
      "repo": "https://github.com/mattpocock/skills",
      "ref": "main",
      "commit": "abeeaf95660ba9e8b7c753eb38f441ca707a8823",
      "path": "skills/engineering/code-review",
      "skill": "code-review",
      "license": "MIT",
      "group": "mattpocock/skills",
      "tree_hash": "sha256:...",
      "hired_at": "2026-11-22T...",
      "updated_at": "2026-11-22T..."
    }
  }
}
```

`hire --all --path <root>` imports every `SKILL.md` under the root, skips the
`--exclude` path segments, and writes one entry per skill with a shared `group`.
`sync --check` resolves each repository/ref once for the whole group. A group is
an expert bundle; the router (`ask-matt` in the worked example) is a member, not
a special case. `group` is a label, not a person: it can name an individual, a
team, a framework, or a monorepo path. The ledger records the source and the
license; it does not assume the author is an individual.

The vendored `skill.json` carries the same repository, commit, path and license
under `source`. `verify` requires the two records to agree and the vendored tree
to match `tree_hash`.

- `hire` copies the skill and the upstream root `LICENSE`.
- `sync --check` resolves the exact branch or tag and compares the pin; it does
  not change the canon. Results are written to `state/sync.json` (ignored).
- `sync --update` replaces the vendored tree and reseals it. Local edits are
  lost; if you intend to diverge, remove the source entry and treat the skill as
  authored instead.
- The MCP server advertises `sync` only while every pin is current. The optional
  `skillz-sync` alarm target requires `sync/current`, so an upstream commit turns
  the light yellow until the pin is updated.

## Authored adapters

Not every source ships a `SKILL.md`. A library can be documented by an **authored
adapter**:

- copy no upstream text wholesale; write the skill for the library;
- record the repository, commit, path and license in `skill.json.source`;
- cite a pinned README or doc in `external.lock.json` with
  `--retention referenced --fetch`, so `verify` can check the hash;
- do not add a `sources.lock.json` entry: there is no upstream skill to sync,
  and the adapter belongs to this repository, not to the upstream.

GlassCN UI is the worked example. If the upstream documentation changes, re-read
it and re-seal the adapter; there is no `sync --update` for an authored skill.

## Derived / external-expert skills

A skill distilled from an external work (video, article, repo, talk) is **derived**,
not authored by the lab. It must make the source obvious for attribution and SEO:

- `skill.json` `source` records the source `type`, `location` (URL/path), and `license`;
  add an `attribution` object (`author`, `author_url`, `source_title`, `source_url`,
  `published`, `video_id`/id as relevant, `license`, `disclaimer`).
- Tag it `derived` and `external-expert` (plus the medium, e.g. `video-essay`).
- Record the source in `external.lock.json` and reference it from `skill.json` `external`.
- The `SKILL.md` opens with a visible `> **Source (derived work):** ...` line (author,
  title, URL, date, id) and an `## Attribution & Source` section with licence/rights,
  a "not affiliated / not endorsed" disclaimer, and a quote/claim ledger where
  verbatim material is used.
- Never copy the source's protected bytes into the repo (no transcripts, captions,
  audio, video, stills, or paywalled text). Keep transcript artifacts off-repo and
  cite by offset/id.
- `bin/skillz verify` enforces the contract for a skill tagged `derived` (or one
  carrying `attribution`): structured attribution, a matching `external.lock.json`
  entry, the visible Source line, `## Attribution & Source`, and no local absolute
  paths. A derived skill is public text with a cited source, not a copy.

## Trios

A **trio** is a relationship over skills, not a fourth tier. Three skills declare
a bundle in `skills/<keeper>/trio.json`:

```json
{
  "schema": 1,
  "kind": "trio",
  "id": "archival",
  "shape": "peer",
  "keeper": "ex",
  "members": [{"skill": "ceaser"}, {"skill": "art"}, {"skill": "ex"}],
  "inspection": {"gate": "trio-gate@1"}
}
```

- `shape` is `peer` (the keeper is a member) or `routed` (the keeper is the
  router and not a member).
- The keeper holds the manifest; there is no `trios/` directory, because a
  second place a skill name lives is a second thing to drift.
- `bin/skillz catalog` registers every `skills/*/trio.json` under **Trios**. The
  catalog lists a trio; it does not validate one. Validation belongs to whichever
  gate owns the bundle, and a malformed manifest is skipped by the index rather
  than stopping it.
- `nickname` is optional and cosmetic — a short name for prose (e.g. `ACE`). The
  `id` is the address; a nickname never replaces it.

## Archive

`archive/<name>/<YYYY-MM-DD>/` holds the retired copy. `ARCHIVE.json` records:

```json
{
  "schema": 1,
  "name": "pouf",
  "tier": "archive",
  "archived_at": "2026-11-21T21:00:00Z",
  "date": "2026-11-21",
  "reason": "superseded",
  "tree_hash": "sha256:...",
  "files": { "...": "..." },
  "source": { "...": "..." }
}
```

The archived tree still contains its `skill.json`. `ARCHIVE.json` is the archive
tier's own manifest; `verify` recomputes both hashes. The directory is treated as
immutable: restore it to change it.

## `external.lock.json`

```json
{
  "schema": 1,
  "entries": {
    "shieldcn-readme": {
      "id": "shieldcn-readme",
      "location": "https://example.com/readme.md",
      "kind": "url",
      "retention": "referenced",
      "sha256": "...",
      "size": 1234,
      "license": "MIT",
      "used_by": ["shieldcn-badges"],
      "added_at": "2026-11-21T21:00:00Z",
      "fetched_at": "2026-11-21T21:05:00Z",
      "storage": "cache/external/shieldcn-readme/readme.md"
    }
  }
}
```

- `retention: owned` means the bytes are committed under `external/<id>/`.
- `retention: referenced` means the bytes live at `location` and may be cached
  under `cache/external/<id>/`; a cache miss is a warning, not a loss of canon.
- `used_by` lists active or archived skill names. An unknown name is a warning.
- `sha256` is recorded when known. If it is present, `verify` checks every
  materialised copy (owned and cached) against it.

## Cache and state

- `cache/` may be emptied by `skillz gc` at any time. Nothing there is canon.
- `state/` holds pids, ports, generated configs, and logs. It is gitignored and
  recreated by `ops/install.sh up`.
- Generated configs under `state/ops/` may contain secrets; the templates under
  `ops/` may not.

## Commits

One logical change per commit. `skillz verify` and `skillz catalog` before
committing. Do not commit `cache/`, `state/`, or generated secrets.
