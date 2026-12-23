#!/usr/bin/env python3
"""Tests for checks in scripts/validate. Standard library only (unittest)."""
import importlib.machinery
import importlib.util
import json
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


def survey_root(survey: dict | None, state: dict | None = None) -> Path:
    root = Path(tempfile.mkdtemp(prefix="validate-survey-")).resolve()
    ctx = root / "docs" / "context"
    ctx.mkdir(parents=True)
    if survey is not None:
        (ctx / ".survey.json").write_text(json.dumps(survey))
    if state is not None:
        (ctx / ".kickstart.json").write_text(json.dumps(state))
    return root


GOOD = {"version": 1, "date": "2026-12-01", "commit": "abc1234",
        "modules": {"api": {"fingerprint": "a" * 40, "scanned": "2026-12-01", "notes": ["Serves orders (inferred: api/Main.java)"]}},
        "inventory": {"version": 1, "modules": []}}


class Survey(unittest.TestCase):
    def errors(self, survey, state=None):
        mod = load()
        root = survey_root(survey, state)
        mod.ROOT = root
        mod.errors.clear()
        mod.check_survey(root)
        mod.check_state(root)
        return list(mod.errors)

    def test_valid_survey_passes(self):
        self.assertEqual(self.errors(GOOD), [])

    def test_bad_fingerprint_note_without_evidence_and_too_many_notes_fail(self):
        bad = json.loads(json.dumps(GOOD))
        bad["modules"]["api"]["fingerprint"] = "xyz"
        self.assertEqual(len(self.errors(bad)), 1)
        bad = json.loads(json.dumps(GOOD))
        bad["modules"]["api"]["notes"] = ["no evidence here"]
        self.assertEqual(len(self.errors(bad)), 1)
        bad["modules"]["api"]["notes"] = ["x (inferred: a)"] * 6
        self.assertEqual(len(self.errors(bad)), 1)

    def test_inventory_must_not_carry_fingerprints(self):
        bad = json.loads(json.dumps(GOOD))
        bad["inventory"]["fingerprints"] = {}
        self.assertEqual(len(self.errors(bad)), 1)

    def test_state_versions_1_and_2_pass_and_3_fails(self):
        for version, expected in ((1, 0), (2, 0), (3, 1)):
            state = {"version": version, "mode": "greenfield", "phases": {}}
            self.assertEqual(len(self.errors(None, state)), expected, version)

    def test_survey_pointer_needs_version_2_and_an_existing_file(self):
        state = {"version": 1, "mode": "brownfield", "phases": {}, "survey": {"file": "docs/context/.survey.json"}}
        self.assertEqual(len(self.errors(GOOD, state)), 1)
        state["version"] = 2
        self.assertEqual(self.errors(GOOD, state), [])
        self.assertEqual(len(self.errors(None, state)), 1)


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


VALID_SPEC = (
    "---\nspec: 001\ntitle: Campaigns\nstatus: draft\ndate: 2026-12-01\n---\n\n"
    "# 001. Campaigns\n\n### AC-1\nGiven a cart\nWhen applied\nThen discounted\n"
)
VALID_CONTRACT = (
    "---\ncontract-for: docs/specs/001-campaigns.md\nstatus: draft\ndate: 2026-12-01\n---\n\n"
    "# Contract: Campaigns\n\n## Endpoints\n\n- `POST /campaigns`\n\n## Open Questions\n\n- [ ] None yet\n"
)


class SpecContract(unittest.TestCase):
    def run_check(self, contract_text: str, create_spec: bool = True) -> list[str]:
        mod = load()
        root = Path(tempfile.mkdtemp(prefix="validate-contract-")).resolve()
        sdir = root / "docs" / "specs"
        sdir.mkdir(parents=True)
        if create_spec:
            (sdir / "001-campaigns.md").write_text(VALID_SPEC)
        (sdir / "001-campaigns.contract.md").write_text(contract_text)
        mod.ROOT = root
        mod.errors.clear()
        mod.check_specs(root)
        return list(mod.errors)

    def test_valid_contract_passes(self):
        self.assertEqual(self.run_check(VALID_CONTRACT), [])

    def test_contract_with_missing_spec_fails(self):
        found = self.run_check(VALID_CONTRACT, create_spec=False)
        self.assertTrue(any("contract-for" in e for e in found), found)

    def test_contract_with_invalid_status_fails(self):
        bad = VALID_CONTRACT.replace("status: draft", "status: shipped")
        found = self.run_check(bad)
        self.assertTrue(any("status" in e for e in found), found)

    def test_contract_missing_open_questions_fails(self):
        bad = VALID_CONTRACT.replace("## Open Questions\n\n- [ ] None yet\n", "")
        found = self.run_check(bad)
        self.assertTrue(any("Open Questions" in e for e in found), found)

    def test_contract_over_200_lines_fails(self):
        bad = VALID_CONTRACT + ("extra line\n" * 200)
        found = self.run_check(bad)
        self.assertTrue(any("200-line" in e for e in found), found)


def plugin(root: Path, name: str, files: dict[str, str]) -> Path:
    base = root / "plugins" / name
    for rel_path, text in files.items():
        target = base / rel_path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text)
    return base


def skill(name: str, rules: str = "1. Ask little.", phrase: str = "do it", description: str = "d") -> str:
    return (f"---\nname: {name}\ndescription: {description}\n---\n\n## Interview rules (binding)\n\n{rules}\n\n"
            f"## Presence (binding)\n\n- Tag `kickstart \u25b8 {name}`.\n- Do you want me to {phrase}?\n\n## Next\n\nBody.\n")


class Plugins(unittest.TestCase):
    def setUp(self):
        self.mod = load()
        self.root = Path(tempfile.mkdtemp(prefix="validate-plugins-")).resolve()
        self.mod.ROOT = self.root
        self.mod.errors.clear()

    def test_shared_copy_must_be_identical(self):
        a = plugin(self.root, "a", {"references/x.md": "one\n", "references/only.md": "a\n"})
        b = plugin(self.root, "b", {"references/x.md": "two\n"})
        self.mod.check_shared_copies([a, b])
        self.assertEqual(len(self.mod.errors), 1)
        self.assertIn("references/x.md", self.mod.errors[0])

    def test_identical_copy_passes(self):
        a = plugin(self.root, "a", {"stacks/x.md": "same\n"})
        b = plugin(self.root, "b", {"stacks/x.md": "same\n"})
        self.mod.check_shared_copies([a, b])
        self.assertEqual(self.mod.errors, [])

    def test_rule_blocks_may_differ_only_in_name_and_gate_phrase(self):
        a = plugin(self.root, "a", {"skills/one/SKILL.md": skill("one", phrase="write docs"),
                                    "skills/two/SKILL.md": skill("two", phrase="plan it")})
        self.mod.check_rule_blocks([a])
        self.assertEqual(self.mod.errors, [])

    def test_changed_rule_block_fails(self):
        a = plugin(self.root, "a", {"skills/one/SKILL.md": skill("one")})
        b = plugin(self.root, "b", {"skills/two/SKILL.md": skill("two", rules="1. Ask a lot.")})
        self.mod.check_rule_blocks([a, b])
        self.assertEqual(len(self.mod.errors), 1)
        self.assertIn("two", self.mod.errors[0])

    def test_unknown_skill_reference_fails(self):
        a = plugin(self.root, "kickstart", {"skills/one/SKILL.md": skill("one")})
        doc = self.root / "README.md"
        doc.write_text("Run /kickstart:one, then `kickstart:gone` and /kickstart-build:one.\n")
        self.mod.check_skill_references([a], [doc])
        self.assertEqual(sorted(e.split("'")[1] for e in self.mod.errors), ["kickstart-build:one", "kickstart:gone"])

    def test_history_may_name_removed_skills(self):
        a = plugin(self.root, "kickstart", {"skills/one/SKILL.md": skill("one")})
        old = self.root / "docs" / "adr" / "0001-a.md"
        old.parent.mkdir(parents=True)
        old.write_text("/kickstart:gone\n")
        self.mod.check_skill_references([a], [old])
        self.assertEqual(self.mod.errors, [])

    def test_kickoff_load_over_budget_fails(self):
        a = plugin(self.root, "kickstart", {"skills/kickoff/SKILL.md": "x" * 36000})
        self.mod.check_budgets([a])
        self.assertIn("kickoff", self.mod.errors[0])

    def test_descriptions_over_budget_fail(self):
        a = plugin(self.root, "kickstart", {"skills/one/SKILL.md": skill("one", description="d" * 2100)})
        self.mod.check_budgets([a])
        self.assertIn("descriptions", self.mod.errors[0])


if __name__ == "__main__":
    unittest.main()
