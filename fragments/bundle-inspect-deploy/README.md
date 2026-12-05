# bundle-inspect-deploy

**What it is.** The checker that satisfies [`bundle-inspect`](../bundle-inspect/README.md),
shipped with the witness that proves it can fail.

This is a **deployment** fragment: it carries code. The address is still the
feature — [`bundle-inspect-deploy.feature`](bundle-inspect-deploy.feature) states
the behaviour, and the nine scenarios are exactly the nine mutations
[`test_inspect.py`](test_inspect.py) applies.

```
web+isotope:iso-bundle-inspect-deploy-v1:80e56f225d8b3a1d
```

## Layout it expects

The checker resolves its inputs from a repository root:

```
<root>/
├── skills/trio-gate/
│   ├── gate.json                     the three isotope links
│   └── scripts/inspect.py            this checker
├── docs/ocd/isotopes/atoms.json      the canon the links resolve against
├── docs/ocd/lattice.json             the position table
├── external.lock.json                the source ledger
└── skills/<keeper>/
    ├── trio.json                     the bundle manifest
    ├── inspection.md                 the human route
    └── inspection.json               the derived record
```

`python3 inspect.py --trio skills/<keeper>/trio.json` runs the read-only check;
`--write` derives the record and refuses to write unless every profile passes.

## What the witness covers

| Mutation | Refused by |
| --- | --- |
| a member with no requirement | requirements profile |
| a home path in shipped text | placement profile |
| two members with one paragraph | placement profile |
| a member edited after sealing | placement profile |
| a gate link that no longer matches the canon | the gate |
| a record value edited by hand | record profile |
| a verdict flipped by hand | record profile |
| `--write` on a broken bundle | the writer |

Run it with `python3 test_inspect.py`. The test builds the layout above in a
temporary root and uses **fixtures** for the atoms and the lattice — a three-entry
atom file and a three-rung ladder. They are deliberately not the canon: the test
proves the checks, not the weights.

## What it does not do

- It does not decide whether a bundle's advice is correct.
- It does not supply the canon. `docs/ocd/isotopes/atoms.json` and
  `docs/ocd/lattice.json` are inputs; in this repository only the fixtures exist.
- It does not make a bundle public-safe. It detects a local path and a
  secret-shaped string; the reader still decides.

## Address and provenance

```
isotope     web+isotope:iso-bundle-inspect-deploy-v1:80e56f225d8b3a1d
satisfies   web+isotope:iso-bundle-inspect-v1:48d10094385353b4
license     AGPL-3.0
```

Derived with `CanonicalizeGherkinToIsotope` (unsigned key, version 1); the
canonical line-set is in [`fragment.json`](fragment.json).
