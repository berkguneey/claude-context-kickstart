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


class Hygiene(unittest.TestCase):
    """The secret scan covers code files, not only documents."""

    def scan(self, name: str, text: str) -> list[str]:
        mod = load()
        root = Path(tempfile.mkdtemp(prefix="validate-hyg-")).resolve()
        target = root / name
        target.write_text(text)
        mod.ROOT = root
        mod.FILES = [target]
        mod.errors.clear()
        mod.check_hygiene()
        return list(mod.errors)

    def test_secret_in_a_python_file_is_flagged(self):
        token = "gh" + "p_" + "a1B2c3D4" * 5
        self.assertEqual(len(self.scan("tool.py", f'TOKEN = "{token}"\n')), 1)

    def test_secret_in_a_shell_script_is_flagged(self):
        token = "gl" + "pat-" + "A1b2C3d4E5f6G7h8I9j0"
        self.assertEqual(len(self.scan("deploy.sh", f"export T={token}\n")), 1)

    def test_clean_code_passes(self):
        self.assertEqual(self.scan("tool.py", "print('hello')\n"), [])

    def test_binary_file_is_skipped(self):
        mod = load()
        root = Path(tempfile.mkdtemp(prefix="validate-hyg-")).resolve()
        target = root / "x.png"
        target.write_bytes(b"\x89PNG\xff\xfe")
        mod.ROOT, mod.FILES = root, [target]
        mod.errors.clear()
        mod.check_hygiene()
        self.assertEqual(mod.errors, [])


if __name__ == "__main__":
    unittest.main()
