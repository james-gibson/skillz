# fragments — non-private behaviours, published as isotopes

A **fragment** is a behaviour from the lab's private canon that carries no
private material, published here as an **isotope**: a Gherkin feature that states
the contract, plus the token that addresses it. The feature is the isotope; the
token is only its address.

A fragment is an addressable addition, and it comes in two kinds:

- **`kind: claim`** — states what must be true. It ships the feature and the
  address, not the implementation, the data, or the private records that satisfy
  it.
- **`kind: deployment`** — ships the code a claim describes, together with a
  witness (a test) that proves the code can fail. The feature is still the
  address; the test is still bound to the scenarios.

Either kind that needs a private path, a credential, or a private-only reference
is not a fragment and stays private.

## Layout

```
fragments/
├── README.md
└── <id>/
    ├── <id>.feature     the behaviour; changing a step changes the token
    ├── fragment.json    the address, the canonical form, the provenance
    ├── README.md        what the claim covers, and what it does not
    └── <files>          kind: deployment only — code plus its witness
```

## Written form

An address is written as a `web+isotope:` URL — `web+isotope:iso-<id>-v<n>:<16 hex>`.
The token is unchanged; the URL is the form a desk (`web+desk:`) resolves.

## Derivation

The token is produced by the canon, never typed:

```
CanonicalizeGherkinToIsotope(feature, nil, "iso-<id>", 1)
  -> iso-<id>-v1:<16 hex>
```

`nil` is the unsigned key: deterministic and reproducible, `signed_at` stays
null until a key signs it. The canon is `github.com/james-gibson/isotope`
(`canonicalization.go`); it hashes the feature name, the scenario names and each
step's normalised text, joins those lines with newlines, and takes
`HMAC-SHA256(..., key)[:16]`.

`fragment.json` records that canonical line-set beside the token so a verifier
does not have to re-parse the feature to know what was signed. Change one step
and the token changes: that is the point, and it is why a revision is a new
fragment rather than an edit.

## Rules

- **Non-private only.** No local absolute path, username, credential, private
  repository name, or reference to a document that is not here.
- **A claim is checkable from its feature alone.** A deployment ships its
  implementation and a witness that can fail; the feature still names the
  scenarios the witness exercises.
- **Data in steps, not tables.** A canonicaliser hashes step text and ignores
  table rows; a table would make the claim blind to the data it names.
- **License follows the repository.** These fragments are AGPL-3.0, like the rest
  of the public cut.
- **A revision is a new address.** Do not edit a published feature in place; add
  `<id>.v2` and `supersedes: <old token>`.

## Index

| Fragment | Kind | Claim | Isotope |
| --- | --- | --- | --- |
| `bundle-inspect` | claim | a bundle of skills is inspected by named profiles, and its record is derived, never typed | `web+isotope:iso-bundle-inspect-v1:48d10094385353b4` |
| `bundle-inspect-deploy` | deployment | the checker refuses every mutation of a bundle record; nine scenarios, nine mutations | `web+isotope:iso-bundle-inspect-deploy-v1:80e56f225d8b3a1d` |
| `bundle-inspect-deploy` (v2) | deployment | adds one constraint: a rotation has a class, and a zero-cost rotation is a witness | `web+isotope:iso-bundle-inspect-deploy-v2:764171ac57469b71` |
