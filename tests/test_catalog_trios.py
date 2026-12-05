"""The catalog registers trios; it does not validate or invent them.

A trio is a relationship over skills, so it has no directory of its own. The
keeper holds `trio.json` and the catalog is the register. Validation belongs to
the gate; a malformed manifest is skipped here rather than stopping the index.
"""

from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from importlib.machinery import SourceFileLoader
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOADER = SourceFileLoader("skillz_catalog", str(ROOT / "bin" / "skillz"))
SPEC = importlib.util.spec_from_loader("skillz_catalog", LOADER)
skillz = importlib.util.module_from_spec(SPEC)
LOADER.exec_module(skillz)


class TrioRowsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.skills = Path(self.tmp.name) / "skills"
        self.skills.mkdir()
        self._skills = skillz.SKILLS
        skillz.SKILLS = self.skills

    def tearDown(self):
        skillz.SKILLS = self._skills
        self.tmp.cleanup()

    def write(self, name, payload):
        directory = self.skills / name
        directory.mkdir()
        (directory / "trio.json").write_text(
            payload if isinstance(payload, str) else json.dumps(payload))

    def test_lists_one_row_per_trio(self):
        self.write("par", {
            "schema": 1, "kind": "trio", "id": "par-realtor-eto", "shape": "peer",
            "keeper": "par", "members": [{"skill": n} for n in ("par", "realtor", "eto")],
            "nickname": "PRE", "inspection": {"gate": "trio-gate@1"},
        })
        self.write("ex", {
            "schema": 1, "kind": "trio", "id": "archival", "shape": "peer",
            "keeper": "ex", "members": [{"skill": n} for n in ("ceaser", "art", "ex")],
            "inspection": {"gate": "trio-gate@1"},
        })
        rows = skillz.trio_rows()
        self.assertEqual([row["id"] for row in rows], ["archival", "par-realtor-eto"])
        self.assertEqual(rows[0]["members"], 3)
        self.assertEqual(rows[0]["gate"], "trio-gate@1")
        self.assertEqual(rows[1]["nickname"], "PRE")

    def test_ignores_a_manifest_that_is_not_a_trio(self):
        self.write("doc", {"schema": 1, "kind": "expert", "id": "not-a-trio"})
        self.assertEqual(skillz.trio_rows(), [])

    def test_ignores_a_malformed_manifest_instead_of_stopping(self):
        self.write("broken", "{ not json")
        self.assertEqual(skillz.trio_rows(), [])

    def test_missing_gate_and_shape_render_as_placeholders(self):
        self.write("bare", {"schema": 1, "kind": "trio", "id": "bare",
                            "members": []})
        row = skillz.trio_rows()[0]
        self.assertEqual(row["shape"], "—")
        self.assertEqual(row["gate"], "—")
        self.assertEqual(row["keeper"], "—")


if __name__ == "__main__":
    unittest.main()
