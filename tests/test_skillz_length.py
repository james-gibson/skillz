"""Tests for the skill-length guard added to `bin/skillz`.

Run: python3 -m unittest discover -s tests
"""

import importlib.machinery
import importlib.util
import os
import tempfile
import unittest
from pathlib import Path

BIN = Path(__file__).resolve().parent.parent / "bin" / "skillz"


def load_skillz():
    # bin/skillz has no .py suffix, so a loader must be named explicitly.
    loader = importlib.machinery.SourceFileLoader("skillz_cli", str(BIN))
    spec = importlib.util.spec_from_loader("skillz_cli", loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return mod


class LengthCheckTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = load_skillz()

    def _file(self, size):
        fh = tempfile.NamedTemporaryFile(delete=False)
        fh.write(b"x" * size)
        fh.close()
        self.addCleanup(os.unlink, fh.name)
        return Path(fh.name)

    def test_description_over_limit_is_error(self):
        f = self._file(10)
        fm = {"description": "a" * (self.m.MAX_DESCRIPTION_CHARS + 1)}
        errors, warnings = self.m.length_checks("demo", fm, f)
        self.assertEqual(len(errors), 1)
        self.assertIn("description", errors[0])
        self.assertEqual(warnings, [])

    def test_description_at_limit_is_ok(self):
        f = self._file(10)
        fm = {"description": "a" * self.m.MAX_DESCRIPTION_CHARS}
        self.assertEqual(self.m.length_checks("demo", fm, f), ([], []))

    def test_skill_md_over_soft_max_warns_not_errors(self):
        f = self._file(self.m.MAX_SKILL_BYTES + 1)
        errors, warnings = self.m.length_checks("demo", {"description": "short"}, f)
        self.assertEqual(errors, [])
        self.assertEqual(len(warnings), 1)
        self.assertIn("SKILL.md", warnings[0])


if __name__ == "__main__":
    unittest.main()
