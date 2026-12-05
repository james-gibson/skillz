#!/usr/bin/env python3
"""Inspect any trio bundle as bob, dd and janitor would.

The gate is a composition of three canonical isotopes, so a new trio links to
the gate instead of copying the checks:

    bob       iso-inspect-file-v1:...   read a named file, answer from its bytes
    dd        iso-search-tree-v1:...    find paths, paragraphs and secrets under a root
    janitor   iso-run-verify-v1:...     run the check that decides pass or fail

The trio manifest (`trio.json`, held by the keeper) is the input. The record
(`inspection.json` beside it) is derived: `--write` is the only writer and it
refuses when any check fails. A read-only run asserts the derived mark, so a
hand-edited record is overwritten or refused, never trusted.

Exit: 0 pass, 1 a check failed, 2 the gate or the manifest is missing/malformed.
"""

import argparse
import hashlib
import json
import math
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

INSPECTORS = ("bob", "dd", "janitor")
GATE_ID = "trio-gate"
SHAPES = ("peer", "routed")
PLACEHOLDER_TICK = "1970-01-01T00:00:00Z"
VERIFIER = "skills/trio-gate/scripts/inspect.py"

JUNK_PARTS = {".git", "__pycache__", ".pytest_cache", ".DS_Store"}
JUNK_SUFFIXES = {".pyc", ".pyo"}

# inspector -> the canonical atom that carries the work
EXPECTED_ATOM = {
    "bob": "inspect-file",
    "dd": "search-tree",
    "janitor": "run-verify",
}

SECRET_SHAPES = (
    re.compile(r"sk-[A-Za-z0-9]{20,}"),
    re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
)
LOCAL_PATH = re.compile(r"(?<![\w.-])(?:~|/home/[^/\s]+|/Users/[^/\s]+|file://)/")


# ------------------------------------------------------------------ helpers


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def tree_files(root):
    out = {}
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root)
        if any(part in JUNK_PARTS for part in rel.parts):
            continue
        if rel.as_posix() == "skill.json":
            continue
        if path.suffix in JUNK_SUFFIXES:
            continue
        if not path.is_file():
            continue
        out[rel.as_posix()] = sha256_file(path)
    return out


def tree_hash(files):
    h = hashlib.sha256()
    for rel in sorted(files):
        h.update(rel.encode("utf-8"))
        h.update(b"\0")
        h.update(bytes.fromhex(files[rel]))
        h.update(b"\n")
    return "sha256:" + h.hexdigest()


def read_json(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError("%s: %s" % (path, exc))


def parse_tick(value):
    if not isinstance(value, str) or not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def paragraphs(text):
    out = set()
    for block in re.split(r"\n\s*\n", text):
        flat = " ".join(block.split())
        if len(flat) >= 120 and not flat.startswith("#"):
            out.add(flat)
    return out


class Gate:
    def __init__(self):
        self.errors = {name: [] for name in INSPECTORS}
        self.errors["manifest"] = []
        self.notes = []

    def fail(self, group, message):
        self.errors[group].append(message)

    def ok(self, groups=None):
        groups = groups or self.errors
        return not any(self.errors[name] for name in groups)


# -------------------------------------------------------------------- gate


def load_gate(root):
    """Read and verify the gate manifest against the isotope canon."""
    root = Path(root)
    manifest = read_json(root / "skills" / GATE_ID / "gate.json")
    atoms = read_json(root / "docs" / "ocd" / "isotopes" / "atoms.json")["atoms"]

    problems = []
    if manifest.get("schema") != 1:
        problems.append("gate schema must be 1")
    if manifest.get("id") != GATE_ID:
        problems.append("gate id must be %r" % GATE_ID)
    if not isinstance(manifest.get("version"), int):
        problems.append("gate version must be an integer")

    checks = manifest.get("checks")
    if not isinstance(checks, list) or len(checks) != len(INSPECTORS):
        problems.append("gate must define exactly %d checks" % len(INSPECTORS))
        checks = []
    seen = []
    for check in checks:
        if not isinstance(check, dict):
            problems.append("a gate check is not an object")
            continue
        inspector = check.get("inspector")
        seen.append(inspector)
        if inspector not in INSPECTORS:
            problems.append("unknown inspector %r" % inspector)
            continue
        atom = check.get("atom")
        if atom != EXPECTED_ATOM[inspector]:
            problems.append("%s: atom must be %r" % (inspector, EXPECTED_ATOM[inspector]))
            continue
        canon = atoms.get(atom)
        if not canon:
            problems.append("%s: atom %r is not in the canon" % (inspector, atom))
            continue
        if check.get("isotope") != canon.get("isotope"):
            problems.append("%s: isotope link %r does not match the canon %r"
                            % (inspector, check.get("isotope"), canon.get("isotope")))
        if check.get("pricing") != canon.get("pricing"):
            problems.append("%s: pricing %r does not match the canon %r"
                            % (inspector, check.get("pricing"), canon.get("pricing")))
    if sorted(seen) != sorted(INSPECTORS):
        problems.append("checks must cover %s exactly" % ", ".join(INSPECTORS))
    return manifest, problems


def expected_addresses(gate):
    return {c["inspector"]: c["isotope"] for c in gate.get("checks", [])
            if c.get("inspector") in INSPECTORS}


# ----------------------------------------------------------------- manifest


def load_trio(root, path):
    root = Path(root)
    path = Path(path)
    if path.is_dir():
        path = path / "trio.json"
    trio = read_json(path)
    keeper = trio.get("keeper")
    if not keeper:
        raise ValueError("%s: keeper is missing" % path)
    return path, trio


def check_manifest(root, trio, gate):
    gate_ = Gate()
    if trio.get("schema") != 1:
        gate_.fail("manifest", "trio schema must be 1")
    if trio.get("kind") != "trio":
        gate_.fail("manifest", "kind must be 'trio'")
    if not str(trio.get("id") or "").strip():
        gate_.fail("manifest", "id is missing")
    if trio.get("shape") not in SHAPES:
        gate_.fail("manifest", "shape must be one of %s" % ", ".join(SHAPES))
    if trio.get("shape") == "routed" and trio.get("router") != trio.get("keeper"):
        gate_.fail("manifest", "a routed trio's router must be its keeper")

    inspection = trio.get("inspection") or {}
    want = "%s@%d" % (GATE_ID, gate["version"])
    if inspection.get("gate") != want:
        gate_.fail("manifest", "inspection.gate must be %r" % want)
    keeper_dir = root / "skills" / str(trio.get("keeper"))
    record = inspection.get("record")
    if not isinstance(record, str) or not record.endswith(".json") or "/" in record:
        gate_.fail("manifest", "inspection.record must be a file name beside the manifest")
    spec = inspection.get("spec")
    if not isinstance(spec, str) or not (keeper_dir / spec).is_file():
        gate_.fail("manifest", "inspection.spec does not resolve under the keeper")

    members = trio.get("members")
    if not isinstance(members, list) or not members:
        gate_.fail("manifest", "members must be a non-empty list")
        members = []
    for member in members:
        skill = member.get("skill") if isinstance(member, dict) else None
        if not skill:
            gate_.fail("manifest", "a member has no skill")
            continue
        if not (root / "skills" / skill / "SKILL.md").is_file():
            gate_.fail("manifest", "member %r is not a skill" % skill)
    if not (root / "skills" / str(trio.get("keeper")) / "SKILL.md").is_file():
        gate_.fail("manifest", "keeper %r is not a skill" % trio.get("keeper"))
    return gate_


# ------------------------------------------------------------------- bob


def check_bob(root, trio, lock):
    gate = Gate()
    requirements = trio.get("requirements")
    if not isinstance(requirements, list):
        gate.fail("bob", "requirements must be a list")
        return gate
    members = [m.get("skill") for m in (trio.get("members") or []) if isinstance(m, dict)]
    seen = []
    for item in requirements:
        if not isinstance(item, dict):
            gate.fail("bob", "a requirement is not an object")
            continue
        member = item.get("member")
        seen.append(member)
        if member not in members and member != trio.get("keeper"):
            gate.fail("bob", "requirement names unknown member %r" % member)
            continue
        if item.get("scope") != member:
            gate.fail("bob", "%s: scope must equal the member" % member)
        for field in ("statement", "invariant"):
            value = item.get(field)
            if not isinstance(value, str) or not value.strip():
                gate.fail("bob", "%s: %s is missing" % (member, field))
            elif re.search(r"<[^>]*>|TODO|TBD|FIXME", value):
                gate.fail("bob", "%s: %s contains a placeholder" % (member, field))
            elif len(value.strip()) < 20:
                gate.fail("bob", "%s: %s is too short" % (member, field))
        verifier = item.get("verifier")
        if not isinstance(verifier, str) or not (root / verifier).exists():
            gate.fail("bob", "%s: verifier does not exist: %r" % (member, verifier))
        klass = item.get("permission_class")
        if klass != "standard":
            gate.fail("bob", "%s: permission class %r is not standard; elevated fails closed"
                      % (member, klass))
        source = item.get("source")
        entry = lock.get(source)
        if not entry:
            gate.fail("bob", "%s: source %r is not in external.lock.json" % (member, source))
        elif member not in (entry.get("used_by") or []):
            gate.fail("bob", "%s: source %r does not list this member in used_by"
                      % (member, source))
    missing = sorted(set(members + [trio.get("keeper")]) - set(seen))
    if missing:
        gate.fail("bob", "no requirement for: %s" % ", ".join(missing))
    extra = sorted(set(map(str, seen)) - set(members + [trio.get("keeper")]))
    if extra:
        gate.fail("bob", "requirements for non-members: %s" % ", ".join(extra))
    return gate


def check_pennies(gate, root, trio, keeper_dir, write):
    """A rotation has a class: priced, witness, or unpriced. Not "free"."""
    block = trio.get("pennies")
    if not isinstance(block, dict):
        gate.fail("bob", "pennies block is missing: a rotation has a class")
        return
    klass = block.get("class")
    if klass not in ("priced", "witness", "unpriced"):
        gate.fail("bob", "pennies.class must be priced, witness or unpriced")
        return
    unit = block.get("unit")
    if not isinstance(unit, str) or not unit.strip():
        gate.fail("bob", "pennies.unit is missing")
    rotations = block.get("rotations")
    spend = block.get("spend_usd")
    evidence = block.get("evidence") or {}

    if klass == "witness":
        if spend not in (0, 0.0):
            gate.fail("bob", "a witness answers for nothing: spend_usd must be 0")
        if not isinstance(rotations, int) or rotations <= 0:
            gate.fail("bob", "a witness needs observed rotations > 0")
        ref = evidence.get("ref")
        target = keeper_dir / ref if isinstance(ref, str) else None
        pending = write and ref == (trio.get("inspection") or {}).get("record")
        if target is None or not target.is_file() and not pending:
            gate.fail("bob", "witness evidence does not resolve under the keeper")
    elif klass == "priced":
        price = block.get("penny_price_usd")
        if not isinstance(price, (int, float)) or price <= 0:
            gate.fail("bob", "a 0-penny rotation is a witness, not a price")
        if not isinstance(rotations, int) or rotations <= 0:
            gate.fail("bob", "a priced rotation needs rotations > 0")
        if not isinstance(spend, (int, float)) or spend <= 0:
            gate.fail("bob", "a priced rotation needs spend_usd > 0")
        digest = evidence.get("sha256")
        if not isinstance(digest, str) or not re.match(r"^sha256:[0-9a-f]{64}$", digest):
            gate.fail("bob", "a price is bound to its evidence: evidence.sha256 is missing")
        measured = parse_tick(block.get("measured_at"))
        if measured is None:
            gate.fail("bob", "a price needs measured_at")
        else:
            if measured.tzinfo is None:  # a date-only stamp is UTC midnight
                measured = measured.replace(tzinfo=timezone.utc)
            if (datetime.now(timezone.utc) - measured).days > 30:
                gate.fail("bob", "the price is older than the 30-day horizon")
    else:
        if not str(block.get("reason") or "").strip():
            gate.fail("bob", "unpriced needs a reason; unmeasured is not cheap")


# -------------------------------------------------------------------- dd


def check_dd(root, trio, lock, write):
    gate = Gate()
    placement = trio.get("placement") or {}
    if placement.get("provenance") != "authored":
        gate.fail("dd", "provenance must be authored, not a fabricated hire")
    if placement.get("public") is not True:
        gate.fail("dd", "placement.public must be true for a canon skill")
    sources = placement.get("sources") or []
    if not sources:
        gate.fail("dd", "placement names no source")
    for source in sources:
        entry = lock.get(source)
        if not entry:
            gate.fail("dd", "placement source %r is not in external.lock.json" % source)
        elif entry.get("retention") != "referenced":
            gate.fail("dd", "placement source %r is not referenced" % source)

    keeper = str(trio.get("keeper"))
    members = [m.get("skill") for m in (trio.get("members") or []) if isinstance(m, dict)]
    units = sorted(set(members + [keeper]))
    bodies = {}
    for member in units:
        root_skill = root / "skills" / member
        skill = root_skill / "SKILL.md"
        manifest_path = root_skill / "skill.json"
        if not skill.is_file():
            gate.fail("dd", "%s: SKILL.md is missing" % member)
            continue
        if not manifest_path.is_file():
            gate.fail("dd", "%s: skill.json is missing (run skillz seal %s)" % (member, member))
            continue
        try:
            manifest = read_json(manifest_path)
        except ValueError as exc:
            gate.fail("dd", "%s: %s" % (member, exc))
            continue
        if manifest.get("tier") != "active":
            gate.fail("dd", "%s: tier is %r, not active" % (member, manifest.get("tier")))
        if (manifest.get("source") or {}).get("type") != "authored":
            gate.fail("dd", "%s: source.type is %r, not authored"
                      % (member, (manifest.get("source") or {}).get("type")))
        files = tree_files(root_skill)
        stale = manifest.get("tree_hash") != tree_hash(files)
        if stale or (manifest.get("files") or {}) != files:
            if write and member == keeper:
                # Writing the record is what stales the keeper, so the seal
                # cannot also be a precondition for writing it.
                gate.notes.append("%s: seal deferred until after --write; run "
                                  "bin/skillz seal %s" % (member, member))
            else:
                gate.fail("dd", "%s: seal is stale (run skillz seal %s)" % (member, member))
                if (manifest.get("files") or {}) != files:
                    gate.fail("dd", "%s: file map differs from manifest (run skillz seal %s)"
                              % (member, member))

        text = skill.read_text(encoding="utf-8")
        bodies[member] = paragraphs(text)
        target = ("inspection.md" if member == keeper
                  else "../%s/inspection.md" % keeper)
        if target not in text:
            gate.fail("dd", "%s: SKILL.md does not link the inspection (%s)" % (member, target))

        for path in sorted(root_skill.rglob("*")):
            if not path.is_file() or path.suffix not in (".md", ".json"):
                continue
            if path.name == "skill.json":
                continue
            body = path.read_text(encoding="utf-8", errors="replace")
            rel = path.relative_to(root).as_posix()
            match = LOCAL_PATH.search(body)
            if match:
                gate.fail("dd", "%s: local path in public text: %r" % (rel, match.group(0)))
            for shape in SECRET_SHAPES:
                if shape.search(body):
                    gate.fail("dd", "%s: secret-shaped string %r" % (rel, shape.pattern))

    for i, left in enumerate(units):
        for right in units[i + 1:]:
            shared = bodies.get(left, set()) & bodies.get(right, set())
            if shared:
                gate.fail("dd", "%s and %s share a paragraph; point, do not copy"
                          % (left, right))
    return gate


# ---------------------------------------------------------------- janitor


def check_janitor(root, trio, gate_manifest, gate_ctx):
    """Verify the record is the arithmetic the manifest implies."""
    gate = Gate()
    record = gate_ctx.get("record")
    read_only = gate_ctx.get("read_only", True)
    keeper_dir = root / "skills" / str(trio.get("keeper"))
    record_rel = (trio.get("inspection") or {}).get("record")

    expected = expected_addresses(gate_manifest)

    if read_only:
        if not isinstance(record, dict):
            gate.fail("janitor", "inspection record is missing; run --write")
            return gate, None
        for field in ("schema", "kind", "gate", "trio", "keeper", "subject", "tick",
                      "verifier", "addresses", "derived", "verdicts"):
            if field not in record:
                gate.fail("janitor", "record.%s is missing" % field)
        if gate.errors["janitor"]:
            return gate, None
        if record.get("schema") != 1:
            gate.fail("janitor", "record schema must be 1")
        if record.get("kind") != "inspection":
            gate.fail("janitor", "record kind must be inspection")
        if record.get("trio") != trio.get("id"):
            gate.fail("janitor", "record.trio %r != manifest id %r"
                      % (record.get("trio"), trio.get("id")))
        if record.get("keeper") != trio.get("keeper"):
            gate.fail("janitor", "record.keeper does not match the manifest")
        if record.get("gate") != "%s@%d" % (GATE_ID, gate_manifest["version"]):
            gate.fail("janitor", "record.gate does not match the gate manifest")
        if record.get("verifier") != VERIFIER:
            gate.fail("janitor", "record.verifier must be %r" % VERIFIER)
        if record.get("addresses") != expected:
            gate.fail("janitor", "record.addresses do not echo the gate's isotope links")
        tick = parse_tick(record.get("tick"))
        if tick is None:
            gate.fail("janitor", "record.tick is not ISO 8601")
        elif record["tick"] == PLACEHOLDER_TICK:
            gate.fail("janitor", "record.tick is still the placeholder; run --write")

    block = trio.get("42i") or {}
    subject = block.get("subject")
    if not str(subject or "").strip():
        gate.fail("janitor", "manifest 42i.subject is empty; a position without a subject is unbound")
    if read_only and record.get("subject") != subject:
        gate.fail("janitor", "record.subject does not match the manifest 42i.subject")

    lattice = read_json(root / "docs" / "ocd" / "lattice.json")
    weights = lattice["weights"]
    rungs = lattice["rungs"]
    real = lattice.get("real", 42)

    distance = block.get("distance")
    exposure = block.get("exposure")
    if not isinstance(distance, int) or distance < 0:
        gate.fail("janitor", "42i.distance must be a non-negative integer")
        return gate, None
    if not isinstance(exposure, int) or exposure < 0:
        gate.fail("janitor", "42i.exposure must be a non-negative integer")
        return gate, None
    families = block.get("families") or []
    if distance or exposure:
        if not families:
            gate.fail("janitor", "non-zero distance or exposure needs named pricing families")
        total = 0
        for item in families:
            family = item.get("family")
            count = item.get("count")
            if family not in weights:
                gate.fail("janitor", "unknown pricing family %r" % family)
                continue
            if not isinstance(count, int) or count < 0:
                gate.fail("janitor", "family %r has a bad count" % family)
                continue
            total += weights[family] * count
        if distance != total:
            gate.fail("janitor", "distance %d does not equal the priced failures %d"
                      % (distance, total))

    burden = distance + exposure
    magnitude = math.sqrt(real ** 2 + burden ** 2)
    phase = math.degrees(math.atan2(burden, real))
    rung = next((r["rung"] for r in rungs if burden <= r["max_distance"]), None)
    if rung is None:
        gate.fail("janitor", "burden %d exceeds every rung" % burden)
        return gate, None
    claim = block.get("claim") or {}
    claimed_tier = claim.get("claimed_tier")
    isotopes = claim.get("isotopes") or []
    if claimed_tier != rung:
        gate.fail("janitor", "claimed tier %r is not the first-fit rung %d"
                  % (claimed_tier, rung))
    if claimed_tier and not isotopes:
        gate.fail("janitor", "tier %r is claimed with no isotope witness" % claimed_tier)
    threshold = rungs[rung]["max_distance"]
    diff = threshold - burden
    if diff < 0:
        boundary, effective = "demoted", 0
    elif diff < 20 and burden > 0:
        boundary, effective = "critical", claimed_tier
    elif diff < 40 and burden > 0:
        boundary, effective = "warning", claimed_tier
    else:
        boundary, effective = "ok", claimed_tier

    derived = {
        "burden": burden,
        "position": "42+%di" % burden,
        "magnitude": magnitude,
        "phase_deg": phase,
        "rung": rung,
        "boundary": boundary,
        "effective_tier": effective,
    }
    declared = (record or {}).get("derived") or {}
    if not read_only:
        return gate, derived
    for field, value in derived.items():
        got = declared.get(field)
        if isinstance(value, float):
            if not isinstance(got, (int, float)) or abs(got - value) > 1e-6:
                gate.fail("janitor", "derived %s %r != recomputed %.6f" % (field, got, value))
        elif got != value:
            gate.fail("janitor", "derived %s %r != recomputed %r" % (field, got, value))
    return gate, derived


# ------------------------------------------------------------------ driver


def inspect(root, trio_path, write=False):
    """Return (gate, manifest, record, derived, gate_manifest) for one trio."""
    root = Path(root)
    gate_manifest, problems = load_gate(root)
    combined = Gate()
    for problem in problems:
        combined.fail("manifest", "gate: %s" % problem)
    if problems:
        return combined, None, None, None, gate_manifest

    try:
        _path, trio = load_trio(root, trio_path)
    except ValueError as exc:
        combined.fail("manifest", str(exc))
        return combined, None, None, None, gate_manifest

    combined.errors["manifest"].extend(check_manifest(root, trio, gate_manifest).errors["manifest"])

    lock = read_json(root / "external.lock.json").get("entries", {})
    combined.errors["bob"].extend(check_bob(root, trio, lock).errors["bob"])
    keeper_dir = root / "skills" / str(trio.get("keeper"))
    check_pennies(combined, root, trio, keeper_dir, write)
    dd = check_dd(root, trio, lock, write)
    combined.errors["dd"].extend(dd.errors["dd"])
    combined.notes.extend(dd.notes)

    record = None
    if not write:
        record_rel = (trio.get("inspection") or {}).get("record")
        if record_rel:
            try:
                record = read_json(root / "skills" / str(trio.get("keeper")) / record_rel)
            except ValueError:
                record = None
    janitor_gate, derived = check_janitor(
        root, trio, gate_manifest, {"record": record, "read_only": not write})
    combined.errors["janitor"].extend(janitor_gate.errors["janitor"])

    if not write and isinstance(record, dict):
        declared = record.get("verdicts") or {}
        verdicts = {name: ("fail" if combined.errors[name] else "pass")
                    for name in INSPECTORS}
        for name in INSPECTORS:
            if declared.get(name) != verdicts[name]:
                combined.fail("janitor", "verdict %s declared %r, derived %r"
                              % (name, declared.get(name), verdicts[name]))
    return combined, trio, record, derived, gate_manifest


def build_record(trio, gate_manifest, derived, stamp):
    addresses = expected_addresses(gate_manifest)
    return {
        "schema": 1,
        "kind": "inspection",
        "gate": "%s@%d" % (GATE_ID, gate_manifest["version"]),
        "trio": trio.get("id"),
        "keeper": trio.get("keeper"),
        "subject": (trio.get("42i") or {}).get("subject"),
        "tick": stamp,
        "verifier": VERIFIER,
        "addresses": addresses,
        "derived": derived or {},
        "verdicts": {},
    }


def write_record(root, trio_path):
    """Derive the mark and write it beside the manifest. Fails closed."""
    gate, trio, _record, derived, gate_manifest = inspect(root, trio_path, write=True)
    if trio is None or not gate.ok():
        return gate, None
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    record = build_record(trio, gate_manifest, derived, stamp)
    record["verdicts"] = {name: ("fail" if gate.errors[name] else "pass")
                          for name in INSPECTORS}
    rel = (trio.get("inspection") or {}).get("record")
    target = Path(root) / "skills" / str(trio.get("keeper")) / rel
    target.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n",
                      encoding="utf-8")
    return gate, target


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--trio", required=True,
                        help="path to a trio.json or to the keeper's skill directory")
    parser.add_argument("--write", action="store_true", help="derive and record the mark")
    parser.add_argument("--json", action="store_true", help="machine-readable output")
    parser.add_argument("--root", default=None,
                        help="repository root (defaults to the one this script lives in)")
    args = parser.parse_args(argv)

    root = Path(args.root) if args.root else Path(__file__).resolve().parents[3]
    try:
        gate, trio, record, derived, gate_manifest = inspect(
            root, args.trio, write=args.write)
    except (OSError, ValueError) as exc:
        print("ERROR   gate unreadable: %s" % exc, file=sys.stderr)
        return 2
    if trio is None:
        for item in gate.errors["manifest"]:
            print("ERROR   manifest %s" % item, file=sys.stderr)
        return 2

    verdicts = {name: ("fail" if gate.errors[name] else "pass")
                for name in INSPECTORS}

    ok = gate.ok()
    payload = {
        "ok": ok,
        "trio": trio.get("id"),
        "keeper": trio.get("keeper"),
        "gate": "%s@%d" % (GATE_ID, gate_manifest["version"]),
        "addresses": expected_addresses(gate_manifest),
        "verdicts": verdicts,
        "errors": {name: items for name, items in gate.errors.items() if items},
        "notes": gate.notes,
    }

    if args.write:
        if not ok:
            if args.json:
                print(json.dumps(payload, indent=2, sort_keys=True))
            else:
                _print(gate, verdicts)
            return 1
        _gate, target = write_record(root, args.trio)
        if args.json:
            print(json.dumps(payload, indent=2, sort_keys=True))
        else:
            _print(gate, verdicts)
            print("wrote %s; reseal with: bin/skillz seal %s"
                  % (target.relative_to(root), trio.get("keeper")))
        return 0

    if args.json:
        print(json.dumps(payload, indent=2, sort_keys=True))
    else:
        _print(gate, verdicts)
    return 0 if ok else 1


def _print(gate, verdicts):
    for name in INSPECTORS:
        print("%-8s %s" % (name, verdicts[name]))
        for item in gate.errors[name]:
            print("  ERROR   %s" % item)
    for item in gate.errors["manifest"]:
        print("ERROR   manifest  %s" % item)
    for item in gate.notes:
        print("note    %s" % item)
    passed = sum(1 for v in verdicts.values() if v == "pass")
    print("inspection: %s (%d/%d inspectors pass)"
          % ("PASS" if gate.ok() else "FAIL", passed, len(INSPECTORS)))


if __name__ == "__main__":
    sys.exit(main())
