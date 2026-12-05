"""Prove the deployment by mutation: every check must be able to fail.

The test lays the deployment out the way a consumer uses it —

    <root>/skills/trio-gate/scripts/inspect.py
    <root>/skills/trio-gate/gate.json
    <root>/docs/ocd/isotopes/atoms.json
    <root>/docs/ocd/lattice.json

— builds a synthetic bundle, passes it through the checker, and then mutates one
thing at a time. Every mutation must be refused, and a derived record must never
be trusted when it disagrees with the recomputation.

The atoms and the lattice below are fixtures, not the canon: they are small
enough to read and exist only so the arithmetic can be exercised offline.
"""

from __future__ import annotations

import importlib.util
import json
import shutil
import tempfile
import unittest
from importlib.machinery import SourceFileLoader
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOADER = SourceFileLoader("trio_gate", str(HERE / "inspect.py"))
SPEC = importlib.util.spec_from_loader("trio_gate", LOADER)
trio_gate = importlib.util.module_from_spec(SPEC)
LOADER.exec_module(trio_gate)

UNITS = ("k1", "m2", "m3")

# The three gate links, as the canon addresses them. A fixture here so the test
# can prove link verification without the full atom library.
ATOMS = {
    "atoms": {
        "inspect-file": {
            "isotope": "iso-inspect-file-v1:3db75a06597c3512",
            "pricing": "scope-compliance",
        },
        "search-tree": {
            "isotope": "iso-search-tree-v1:a30b1b58ad3e1e6c",
            "pricing": "scope-compliance",
        },
        "run-verify": {
            "isotope": "iso-run-verify-v1:d75a681f31e049bb",
            "pricing": "declared-behavior-compliance",
        },
    }
}

# A fixture ladder, not the canon's table. Enough to place burden 0.
LATTICE = {
    "real": 42,
    "weights": {
        "scope-compliance": 20,
        "declared-behavior-compliance": 12,
        "state-bleed-detection": 28,
    },
    "rungs": [
        {"rung": 0, "name": "Absolute Zero", "max_distance": 0},
        {"rung": 1, "name": "Read-Only", "max_distance": 20},
        {"rung": 2, "name": "Harness Tools", "max_distance": 60},
    ],
}


def lay_out(root):
    """Put the deployment where a consumer keeps it, with fixture canon."""
    gate_dir = root / "skills" / "trio-gate"
    (gate_dir / "scripts").mkdir(parents=True)
    shutil.copy(HERE / "inspect.py", gate_dir / "scripts" / "inspect.py")
    shutil.copy(HERE / "gate.json", gate_dir / "gate.json")
    (root / "docs" / "ocd" / "isotopes").mkdir(parents=True)
    (root / "docs" / "ocd" / "isotopes" / "atoms.json").write_text(
        json.dumps(ATOMS, indent=2))
    (root / "docs" / "ocd" / "lattice.json").write_text(
        json.dumps(LATTICE, indent=2))


def seal(root, name):
    """Recompute the seal for a synthetic skill."""
    directory = root / "skills" / name
    files = trio_gate.tree_files(directory)
    manifest = json.loads((directory / "skill.json").read_text())
    manifest["tree_hash"] = trio_gate.tree_hash(files)
    manifest["files"] = files
    (directory / "skill.json").write_text(json.dumps(manifest, indent=2))


class BundleInspectDeployTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        lay_out(self.root)
        (self.root / "external.lock.json").write_text(json.dumps({
            "schema": 1,
            "entries": {
                "src-demo": {
                    "id": "src-demo",
                    "kind": "path",
                    "retention": "referenced",
                    "used_by": list(UNITS),
                    "location": "demo",
                }
            },
        }))
        for index, name in enumerate(UNITS):
            directory = self.root / "skills" / name
            directory.mkdir(parents=True)
            (directory / "SKILL.md").write_text(
                "---\nname: %s\ndescription: synthetic %s for the gate test.\n---\n\n"
                "# %s\n\nSynthetic member %d with a paragraph that is long enough to be "
                "considered by the duplicate scan, and unique to this member.\n\n## Inspection\n\n"
                "%s\n"
                % (name, name, name, index,
                   "[inspection.md](inspection.md)" if name == "k1"
                   else "[inspection](../k1/inspection.md)")
            )
            (directory / "skill.json").write_text(json.dumps({
                "schema": 1,
                "name": name,
                "description": "synthetic",
                "tier": "active",
                "source": {"type": "authored", "location": None, "ref": None,
                           "license": None},
            }))
            seal(self.root, name)

        keeper = self.root / "skills" / "k1"
        (keeper / "inspection.md").write_text("# Inspection\n\nSynthetic route.\n")
        self.manifest = {
            "schema": 1,
            "kind": "trio",
            "id": "demo-trio",
            "shape": "peer",
            "keeper": "k1",
            "router": None,
            "members": [{"skill": n, "route": "r", "artifact": "a"} for n in UNITS],
            "requirements": [
                {
                    "member": n,
                    "statement": "A synthetic requirement that is long enough to pass.",
                    "scope": n,
                    "invariant": "the synthetic invariant is checkable and bounded",
                    "verifier": "skills/trio-gate/scripts/inspect.py",
                    "permission_class": "standard",
                    "source": "src-demo",
                }
                for n in UNITS
            ],
            "promotion": None,
            "inspection": {"gate": "trio-gate@1", "record": "inspection.json",
                           "spec": "inspection.md"},
            "placement": {"public": True, "provenance": "authored", "tier": "active",
                          "sources": ["src-demo"]},
            "42i": {"subject": "synthetic trio at this tick", "distance": 0,
                    "exposure": 0, "families": [],
                    "claim": {"claimed_tier": 0, "isotopes": []}},
            "pennies": {
                "unit": "skillz/trio/demo/inspection",
                "class": "witness",
                "rotations": 3,
                "spend_usd": 0,
                "evidence": {"kind": "witness", "ref": "inspection.json"},
                "measured_at": "2026-12-05",
            },
        }
        self.write_manifest()
        gate, target = trio_gate.write_record(self.root, keeper / "trio.json")
        self.assertTrue(gate.ok(), gate.errors)
        self.assertIsNotNone(target)
        seal(self.root, "k1")

    def tearDown(self):
        self.tmp.cleanup()

    # ------------------------------------------------------------- helpers

    def write_manifest(self):
        (self.root / "skills" / "k1" / "trio.json").write_text(
            json.dumps(self.manifest, indent=2))

    def reseal_keeper(self):
        seal(self.root, "k1")

    def run_gate(self, write=False):
        return trio_gate.inspect(self.root, self.root / "skills" / "k1" / "trio.json",
                                 write=write)

    def record_path(self):
        return self.root / "skills" / "k1" / "inspection.json"

    # --------------------------------------------------------------- tests

    def test_a_correct_bundle_passes(self):
        gate, trio, record, derived, _gate = self.run_gate()
        self.assertTrue(gate.ok(), gate.errors)
        self.assertEqual(derived["position"], "42+0i")
        self.assertEqual(record["verdicts"],
                         {"bob": "pass", "dd": "pass", "janitor": "pass"})

    def test_a_missing_requirement_is_refused(self):
        self.manifest["requirements"] = self.manifest["requirements"][:-1]
        self.write_manifest()
        self.reseal_keeper()
        gate, _trio, _record, _derived, _gate = self.run_gate()
        self.assertFalse(gate.ok())
        self.assertTrue(any("no requirement for" in e for e in gate.errors["bob"]))

    def test_a_local_path_is_refused(self):
        skill = self.root / "skills" / "m3" / "SKILL.md"
        skill.write_text(skill.read_text() + "\nSee ~/private/notes.md for details.\n")
        seal(self.root, "m3")
        gate, _trio, _record, _derived, _gate = self.run_gate()
        self.assertFalse(gate.ok())
        self.assertTrue(any("local path" in e for e in gate.errors["dd"]))

    def test_a_copied_paragraph_is_refused(self):
        keeper = self.root / "skills" / "k1"
        text = (keeper / "SKILL.md").read_text()
        paragraph = [p for p in text.split("\n\n")
                     if p.startswith("Synthetic member 0")][0]
        other = self.root / "skills" / "m2" / "SKILL.md"
        other_text = other.read_text()
        other_paragraph = [p for p in other_text.split("\n\n")
                           if p.startswith("Synthetic member 1")][0]
        other.write_text(other_text.replace(other_paragraph, paragraph))
        seal(self.root, "m2")
        gate, _trio, _record, _derived, _gate = self.run_gate()
        self.assertFalse(gate.ok())
        self.assertTrue(any("share a paragraph" in e for e in gate.errors["dd"]))

    def test_a_stale_seal_is_refused(self):
        skill = self.root / "skills" / "m2" / "SKILL.md"
        skill.write_text(skill.read_text() + "\nAn edit after sealing.\n")
        gate, _trio, _record, _derived, _gate = self.run_gate()
        self.assertFalse(gate.ok())
        self.assertTrue(any("seal is stale" in e for e in gate.errors["dd"]))

    def test_a_rotten_link_is_refused(self):
        path = self.root / "skills" / "trio-gate" / "gate.json"
        gate_manifest = json.loads(path.read_text())
        gate_manifest["checks"][0]["isotope"] = "iso-inspect-file-v1:0000000000000000"
        path.write_text(json.dumps(gate_manifest))
        gate, trio, _record, _derived, _gate = self.run_gate()
        self.assertFalse(gate.ok())
        self.assertIsNone(trio)
        self.assertTrue(any("does not match the canon" in e
                            for e in gate.errors["manifest"]))

    def test_a_hand_edited_derivation_is_refused(self):
        record = json.loads(self.record_path().read_text())
        record["derived"]["magnitude"] = 42.5
        self.record_path().write_text(json.dumps(record))
        gate, _trio, _record, _derived, _gate = self.run_gate()
        self.assertFalse(gate.ok())
        self.assertTrue(any("magnitude" in e for e in gate.errors["janitor"]))

    def test_a_hand_edited_verdict_is_refused(self):
        record = json.loads(self.record_path().read_text())
        record["verdicts"]["janitor"] = (
            "fail" if record["verdicts"]["janitor"] == "pass" else "pass")
        self.record_path().write_text(json.dumps(record))
        gate, _trio, _record, _derived, _gate = self.run_gate()
        self.assertFalse(gate.ok())
        self.assertTrue(any("verdict janitor declared" in e
                            for e in gate.errors["janitor"]))

    def test_a_zero_price_is_refused(self):
        self.manifest["pennies"].update({
            "class": "priced", "penny_price_usd": 0, "spend_usd": 1.2,
            "evidence": {"sha256": "sha256:" + "a" * 64},
        })
        self.write_manifest()
        self.reseal_keeper()
        gate, _trio, _record, _derived, _gate = self.run_gate()
        self.assertFalse(gate.ok())
        self.assertTrue(any("0-penny" in e for e in gate.errors["bob"]))

    def test_a_witness_with_spend_is_refused(self):
        self.manifest["pennies"]["spend_usd"] = 1.2
        self.write_manifest()
        self.reseal_keeper()
        gate, _trio, _record, _derived, _gate = self.run_gate()
        self.assertFalse(gate.ok())
        self.assertTrue(any("answers for nothing" in e for e in gate.errors["bob"]))

    def test_unpriced_needs_a_reason(self):
        self.manifest["pennies"] = {"unit": "skillz/trio/demo/inspection",
                                    "class": "unpriced"}
        self.write_manifest()
        self.reseal_keeper()
        gate, _trio, _record, _derived, _gate = self.run_gate()
        self.assertFalse(gate.ok())
        self.assertTrue(any("unmeasured is not cheap" in e
                            for e in gate.errors["bob"]))

    def test_a_missing_class_is_refused(self):
        del self.manifest["pennies"]
        self.write_manifest()
        self.reseal_keeper()
        gate, _trio, _record, _derived, _gate = self.run_gate()
        self.assertFalse(gate.ok())
        self.assertTrue(any("a rotation has a class" in e
                            for e in gate.errors["bob"]))

    def test_a_broken_bundle_is_never_written(self):
        self.manifest["requirements"][0]["invariant"] = "TODO"
        self.write_manifest()
        self.reseal_keeper()
        gate, _trio, _record, _derived, _gate = self.run_gate(write=True)
        self.assertFalse(gate.ok())
        self.assertTrue(any("placeholder" in e for e in gate.errors["bob"]))


if __name__ == "__main__":
    unittest.main()
