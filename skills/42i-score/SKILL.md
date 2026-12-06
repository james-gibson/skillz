---
name: 42i-score
description: >-
  Use when scoring a pickled-onions seed or comparing seeds — calculate the 42i
  magnitude, direction, chain and imaginary component, find fictional roots, and
  express the result as complex notation, a tuple or prose. Not for authoring
  Gherkin facts or validating a whole world; use ingest-fact or integrity-scan.
---

# 42i Score Calculator Skill

Identify fictional roots and calculate 42i scores for pickled-onions seeds.

Paths in this skill are relative to the pickled-onions world root (the directory
holding `features/`, `seeds/`, `WORLD.md`, `.pickled/` and `seeds-data.json`).
The calculator lives at `scripts/42i-cli.js`.

## Purpose

Analyze seeds in the pickled-onions world-builder:
- Calculate 42i distance metrics (magnitude, direction, imaginary component)
- Identify fictional roots (seeds with no derives-from)
- Analyze tensions between seeds
- Generate complex notation: `42 + 3.7i`
- Support multiple output formats: complex, tuple, narrative

## Invocation

```
/42i-score <query>

<query> can be:
  seed "<name>"                   # Get 42i score for a seed
  roots                           # List all fictional roots
  analyze "<seedA>" "<seedB>"     # Analyze tension between two seeds
  list [kind]                     # List seeds by kind
  info "<name>"                   # Show detailed seed info
```

## Examples

```
/42i-score seed "fire-weakening-wtc" z2-relational narrative
/42i-score roots
/42i-score analyze "shakespeare-romeo-juliet" "romeo-jules-future"
/42i-score info "lemonseeds"
```

## Output

The skill returns:

**Complex Notation Mode** (default):
```
42i Score for "seed-name"
═══════════════════════════════════════════
Complex notation: 42 + 3.7i
Z-axis: z0-physical (weight: 1)
Direction: design-pattern
Tilde chain: 42-direct
Imaginary component: real+imaginary
Fictional root: ✗ No
```

**Tuple Mode**:
```
(magnitude: 3.7, direction: "design-pattern", chain: "42-direct")
```

**Narrative Mode**:
```
"seed-name" is a design-pattern-type seed.
It derives from: parent-seed-1, parent-seed-2

In the 42i space:
  • Complex position: 42 + 3.7i
  • Distance from seed-42: 5 (z0 magnitude: 5)
  • Direction: design-pattern
  • Imaginary component: real+imaginary
```

## Key Concepts

### 42i Space
The imaginary dimension where all uncharacterised distances from ground truth (seed-42) are expressed.

- **Magnitude**: `distance × z_weight` where z_weight ∈ {1, 2, 4, 8} by layer
- **Direction**: The kind of departure (design-pattern, genre-fiction, adaptation, etc.)
- **Chain**: The tilde context path (how the seed is one step away from seed-42)

### Fictional Roots
Seeds that originate from pickled-onions itself:
- No `derives-from` field
- Type is `world` or `interpretive`
- Purely imaginary departures from seed-42

### Z-Axis Layers
- **z0-physical**: Spatial and object properties (weight: 1)
- **z1-temporal**: Events, sequences, before/after (weight: 2)
- **z2-relational**: Ownership, causality, connections (weight: 4)
- **z3-epistemic**: Knowledge, belief, perception (weight: 8)

## References

- Seed definitions: `/seeds/*/README.md`
- Theory: `/process.md` (42i section)
- Metadata: `/seeds-data.json`
