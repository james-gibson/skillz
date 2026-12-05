"""The derived-skill provenance gate fails closed.

A derived skill is public text with a cited source. The checks live in
`bin/skillz verify`; this test pins the contract so the next derived skill cannot
silently drop its attribution, its external citation, or its public-safe text.
"""

from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from importlib.machinery import SourceFileLoader
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOADER = SourceFileLoader("skillz_derived", str(ROOT / "bin" / "skillz"))
SPEC = importlib.util.spec_from_loader("skillz_derived", LOADER)
skillz = importlib.util.module_from_spec(SPEC)
LOADER.exec_module(skillz)

SOURCE_URL = "https://example.test/video"


def manifest(**overrides):
    base = {
        "schema": 1,
        "name": "demo-derived",
        "source": {
            "type": "url",
            "location": SOURCE_URL,
            "ref": None,
            "license": "CC-BY-4.0",
        },
        "attribution": {
            "author": "Example Creator",
            "author_url": "https://example.test/@creator",
            "source_title": "Example work",
            "source_url": SOURCE_URL,
            "published": "2026-12-01",
            "license": "CC-BY-4.0",
            "disclaimer": "Independent derived summary; not affiliated.",
        },
        "external": ["src-demo"],
        "tags": ["derived"],
    }
    base.update(overrides)
    return base


class DerivedProvenanceTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.skill = self.root / "skills" / "demo-derived"
        (self.skill / "references").mkdir(parents=True)
        (self.skill / "references" / "attribution.md").write_text("# Attribution\n")
        (self.skill / "SKILL.md").write_text(
            "# demo-derived\n\n"
            "> **Source (derived work):** [Example work](%s) by Example Creator.\n\n"
            "## Attribution & Source\n\n"
            "This skill is not affiliated and not endorsed.\n" % SOURCE_URL
        )
        self.lock = {
            "src-demo": {
                "id": "src-demo",
                "kind": "url",
                "retention": "referenced",
                "location": SOURCE_URL,
                "used_by": ["demo-derived"],
            }
        }
        self.write(manifest())

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, data):
        (self.skill / "skill.json").write_text(json.dumps(data, indent=2))

    def errors(self):
        data = json.loads((self.skill / "skill.json").read_text())
        return skillz.derived_errors("demo-derived", data, self.skill, self.lock)

    def test_well_formed_derived_skill_passes(self):
        self.assertEqual(self.errors(), [])

    def test_missing_attribution_fails(self):
        data = manifest()
        data.pop("attribution")
        self.write(data)
        self.assertTrue(any("no attribution object" in e for e in self.errors()))

    def test_url_source_is_derived_even_without_the_tag(self):
        data = manifest(tags=[])
        data.pop("attribution")
        self.write(data)
        self.assertTrue(any("no attribution object" in e for e in self.errors()))

    def test_source_url_must_match(self):
        data = manifest()
        data["attribution"] = dict(data["attribution"], source_url="https://elsewhere.test")
        self.write(data)
        self.assertTrue(any("source.location does not match" in e for e in self.errors()))

    def test_external_citation_is_required(self):
        self.lock = {}
        self.assertTrue(any("not in external.lock.json" in e for e in self.errors()))

    def test_visible_source_line_is_required(self):
        (self.skill / "SKILL.md").write_text("# demo-derived\n\nNo source here.\n")
        self.assertTrue(any("Source (derived work)" in e for e in self.errors()))

    def test_local_path_is_refused(self):
        (self.skill / "SKILL.md").write_text(
            (self.skill / "SKILL.md").read_text() + "\nSee ~/private/notes.md.\n")
        self.assertTrue(any("local path" in e for e in self.errors()))


if __name__ == "__main__":
    unittest.main()
