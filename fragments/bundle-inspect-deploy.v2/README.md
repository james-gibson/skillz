# bundle-inspect-deploy (v2)

**What it is.** The checker that satisfies [`bundle-inspect`](../bundle-inspect/README.md),
now with one more constraint: **a rotation has a class**.

This supersedes [`web+isotope:iso-bundle-inspect-deploy-v1:80e56f225d8b3a1d`](../bundle-inspect-deploy/README.md).
The claim is unchanged; the deployment is stricter, and v1 remains a valid
deployment of it.

```
web+isotope:iso-bundle-inspect-deploy-v2:764171ac57469b71
satisfies web+isotope:iso-bundle-inspect-v1:48d10094385353b4
```

## What v2 adds

A bundle manifest must state what one rotation costs, in the ledger's three
classes:

| class | means |
| --- | --- |
| `priced` | spend per rotation, bound to an evidence digest and a `measured_at` inside the 30-day horizon |
| `witness` | local and deterministic: zero spend while rotations were observed |
| `unpriced` | nothing claimed, with a reason |

A **zero-cost rotation is a witness**, never a price of zero — the contradiction
the price ledger already refuses with `-32001`. A price without evidence is a
claim about nothing; an unmeasured operation is not cheap.

The class is a property of the **bundle**, not of its members. The members do not
need to know they are priced.

## Layout it expects

```
<root>/
├── skills/trio-gate/
│   ├── gate.json                     the three isotope links
│   └── scripts/inspect.py            this checker
├── docs/ocd/isotopes/atoms.json      the canon the links resolve against
├── docs/ocd/lattice.json             the position table
├── external.lock.json                the source ledger
└── skills/<keeper>/
    ├── trio.json                     the bundle manifest, including `pennies`
    ├── inspection.md                 the human route
    └── inspection.json               the derived record
```

## What the witness covers

Eleven scenarios, thirteen mutations:

| Mutation | Refused by |
| --- | --- |
| a member with no requirement | requirements |
| a home path in shipped text | placement |
| two members with one paragraph | placement |
| a member edited after sealing | placement |
| a gate link that no longer matches the canon | the gate |
| a record value edited by hand | record |
| a verdict flipped by hand | record |
| a rotation with no class | requirements |
| a rotation priced at zero | requirements |
| a witness with spend | requirements |
| an unpriced unit with no reason | requirements |
| `--write` on a broken bundle | the writer |

Run `python3 test_inspect.py`. The atoms and lattice in the test are fixtures,
not the canon.

## Address and provenance

```
isotope     web+isotope:iso-bundle-inspect-deploy-v2:764171ac57469b71
supersedes  web+isotope:iso-bundle-inspect-deploy-v1:80e56f225d8b3a1d
satisfies   web+isotope:iso-bundle-inspect-v1:48d10094385353b4
license     AGPL-3.0
```

Derived with `CanonicalizeGherkinToIsotope` (unsigned key, version 2); the
canonical line-set is in [`fragment.json`](fragment.json).
