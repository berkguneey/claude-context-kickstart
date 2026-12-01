#!/usr/bin/env python3
"""Tests for checks in scripts/validate. Standard library only (unittest)."""
import importlib.machinery
import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "validate"


def load():
    loader = importlib.machinery.SourceFileLoader("kickstart_validate", str(SCRIPT))
    spec = importlib.util.spec_from_loader("kickstart_validate", loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return mod


ADR = "---\nstatus: proposed\ndate: 2026-12-01\ndeciders: author\n---\n\n# {n}. {t}\n\nBody.\n"


def make_root(listed: list[str], present: list[str]) -> Path:
    root = Path(tempfile.mkdtemp(prefix="validate-adr-")).resolve()
    adr = root / "docs" / "adr"
    adr.mkdir(parents=True)
    for name in present:
        (adr / name).write_text(ADR.format(n=name[:4], t="Title"))
    index = "# Architecture decision records\n\n" + "".join(f"- [{n[:4]}]({n}): Title (proposed)\n" for n in listed)
    (adr / "README.md").write_text(index)
    return root


class AdrIndex(unittest.TestCase):
    def run_check(self, listed, present):
        mod = load()
        root = make_root(listed, present)
        mod.ROOT = root  # validate refuses to read outside its root, on purpose
        mod.errors.clear()
        mod.check_adrs(root)
        return [e for e in mod.errors if "ADR index" in e]

    def test_complete_index_passes(self):
        names = ["0001-a.md", "0002-b.md"]
        self.assertEqual(self.run_check(names, names), [])

    def test_unlisted_adr_fails(self):
        found = self.run_check(["0001-a.md"], ["0001-a.md", "0002-b.md"])
        self.assertEqual(len(found), 1)
        self.assertIn("0002-b.md", found[0])

    def test_missing_index_is_not_an_error(self):
        mod = load()
        root = make_root([], ["0001-a.md"])
        (root / "docs" / "adr" / "README.md").unlink()
        mod.ROOT = root
        mod.errors.clear()
        mod.check_adrs(root)
        self.assertEqual([e for e in mod.errors if "ADR index" in e], [])


if __name__ == "__main__":
    unittest.main()
