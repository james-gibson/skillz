# bundle-inspect

**Claim.** A bundle of skills is inspected by named profiles, and its record is
derived from the bundle, never typed by hand.

A bundle is a manifest that names its members and a keeper, declares one
requirement per member (statement, scope, invariant, verifier, permission class,
source), and points at a record. Inspection answers three questions from
different evidence:

- **requirements** — does every member declare a checkable requirement whose
  verifier exists and whose source is recorded?
- **placement** — are the members sealed, authored, public-safe, and not copies
  of one another?
- **record** — is every derived value recomputed, and does each declared verdict
  equal the one the inspection derives?

## What the feature fixes

- a member with no requirement is named, not passed;
- two members that copy one paragraph are named together;
- a member whose tree changed after sealing is sent back to its seal;
- a hand-edited verdict is refused, and reported against the derived one;
- a record is written only when every profile passes.

## What it does not cover

- **Whether the bundle's advice is correct.** That is the bundle's own promotion
  decision and the reader's judgement.
- **Pricing or position arithmetic.** A deployment may recompute a position from
  its own pinned table; this fragment only requires that the record be derived.
- **The implementation.** How a profile detects a copied paragraph, or recomputes
  a seal, is deployment detail. The claim is that the inspection happens and the
  record is derived — not which library runs it.

## Address

```
web+isotope:iso-bundle-inspect-v1:48d10094385353b4
```

Derived with the canon at `github.com/james-gibson/isotope`
(`CanonicalizeGherkinToIsotope`, unsigned, version 1). The canonical line-set is
recorded in `fragment.json`; changing any step changes the token.
