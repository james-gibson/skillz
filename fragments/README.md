# fragments — non-private behaviours, published as isotopes

A **fragment** is a behaviour from the lab's private canon that carries no
private material, published here as an **isotope**: a Gherkin feature that states
the contract, plus the token that addresses it. The feature is the isotope; the
token is only its address.

Fragments are claims, not deployments. Publishing a claim publishes what must be
true; it does not ship the implementation, the data, or the private records that
satisfy it. A fragment that needs a private path, a credential, or a
private-only reference is not a fragment and stays private.

## Layout

```
fragments/
├── README.md
└── <id>/
    ├── <id>.feature     the behaviour; changing a step changes the token
    ├── fragment.json    the address, the canonical form, the provenance
    └── README.md        what the claim covers, and what it does not
```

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
- **A claim, not an implementation.** The deployment stays where it runs. A
  fragment must be checkable from its feature alone.
- **Data in steps, not tables.** A canonicaliser hashes step text and ignores
  table rows; a table would make the claim blind to the data it names.
- **License follows the repository.** These fragments are AGPL-3.0, like the rest
  of the public cut.
- **A revision is a new address.** Do not edit a published feature in place; add
  `<id>.v2` and `supersedes: <old token>`.

## Index

| Fragment | Claim | Isotope |
| --- | --- | --- |
| `bundle-inspect` | a bundle of skills is inspected by named profiles, and its record is derived, never typed | `iso-bundle-inspect-v1:48d10094385353b4` |
