"""Inventory groups real copies by name; symlinks are views, not copies."""

from __future__ import annotations

import importlib.util
import unittest
from importlib.machinery import SourceFileLoader
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOADER = SourceFileLoader("skillz_inventory", str(ROOT / "bin" / "skillz"))
SPEC = importlib.util.spec_from_loader("skillz_inventory", LOADER)
skillz = importlib.util.module_from_spec(SPEC)
LOADER.exec_module(skillz)


def row(name, hash_, path, symlink=False, status="candidate"):
    return {"name": name, "hash": hash_, "path": path,
            "symlink": symlink, "status": status}


class DuplicateGroupsTest(unittest.TestCase):
    def test_identical_copies_are_one_group(self):
        groups = skillz.duplicate_groups([
            row("lab-cluster", "sha256:aaa", "~/a/lab-cluster"),
            row("lab-cluster", "sha256:aaa", "~/b/lab-cluster"),
        ])
        self.assertEqual(len(groups), 1)
        self.assertEqual(groups[0]["verdict"], "identical")
        self.assertEqual(groups[0]["copies"], 2)
        self.assertEqual(groups[0]["hashes"], 1)

    def test_divergent_copies_are_flagged(self):
        groups = skillz.duplicate_groups([
            row("legume-content", "sha256:aaa", "~/a/legume-content"),
            row("legume-content", "sha256:bbb", "~/b/legume-content"),
        ])
        self.assertEqual(groups[0]["verdict"], "divergent")
        self.assertEqual(groups[0]["hashes"], 2)

    def test_symlinks_are_not_copies(self):
        groups = skillz.duplicate_groups([
            row("par", "sha256:aaa", "~/a/par"),
            row("par", "sha256:aaa", "~/.agents/skills/par", symlink=True,
                status="linked"),
        ])
        self.assertEqual(groups, [])

    def test_a_single_copy_is_not_a_duplicate(self):
        self.assertEqual(skillz.duplicate_groups([row("par", "sha256:aaa", "~/a/par")]), [])

    def test_groups_are_sorted_by_name(self):
        groups = skillz.duplicate_groups([
            row("zeta", "sha256:a", "~/a/zeta"),
            row("zeta", "sha256:a", "~/b/zeta"),
            row("alpha", "sha256:a", "~/a/alpha"),
            row("alpha", "sha256:a", "~/b/alpha"),
        ])
        self.assertEqual([g["name"] for g in groups], ["alpha", "zeta"])


if __name__ == "__main__":
    unittest.main()
