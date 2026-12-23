#!/usr/bin/env python3
"""Tests for plugins/kickstart/hooks/receipt.py. Standard library only."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOK = Path(__file__).resolve().parent.parent / "plugins" / "kickstart" / "hooks" / "receipt.py"
failures = 0
failed = []


def run(tool, rel, cwd, env=None, raw=None):
    payload = raw if raw is not None else json.dumps({"tool_name": tool, "tool_input": {"file_path": os.path.join(cwd, rel)}, "cwd": cwd})
    r = subprocess.run([sys.executable, str(HOOK)], input=payload, capture_output=True, text=True, env={**os.environ, **(env or {})})
    return r.returncode, r.stdout.strip()


def expect(name, ok):
    global failures
    failures += 0 if ok else 1
    if not ok:
        failed.append(name)
    print(f"{'ok  ' if ok else 'FAIL'}  {name}")


def run_all() -> None:
    d = tempfile.mkdtemp(prefix="receipt-")
    for sub in ("docs/context", "docs/adr", "docs/specs", "src"):
        Path(d, sub).mkdir(parents=True)
    Path(d, "docs/context/PRODUCT.md").write_text("---\na: b\n---\n- [ ] one\n- [ ] two\n- [x] done\n")
    Path(d, "docs/adr/0001-x.md").write_text("---\ndeciders: unknown\n---\n# x\n")
    Path(d, "docs/specs/001-campaigns.contract.md").write_text("---\ncontract-for: docs/specs/001-campaigns.md\n---\n- [ ] rounding?\n")
    Path(d, "README.md").write_text("hi\n")
    Path(d, "CLAUDE.md").write_text("# c\n")

    code, out = run("Write", "docs/context/PRODUCT.md", d)
    msg = json.loads(out)["systemMessage"] if out else ""
    expect("context doc gets a receipt with counts", code == 0 and "wrote docs/context/PRODUCT.md" in msg and "6 lines" in msg and "2 open questions" in msg)
    code, out = run("Write", "docs/specs/001-campaigns.contract.md", d)
    msg = json.loads(out)["systemMessage"] if out else ""
    expect("feature contract gets a receipt with counts", code == 0 and "wrote docs/specs/001-campaigns.contract.md" in msg and "4 lines" in msg and "1 open question" in msg)
    code, out = run("Edit", "docs/adr/0001-x.md", d)
    expect("ADR gets a receipt without a question count", code == 0 and "wrote docs/adr/0001-x.md" in out and "open question" not in out)
    expect("README.md gets nothing", run("Write", "README.md", d) == (0, ""))
    expect("source file gets nothing", run("Write", "src/a.py", d) == (0, ""))
    expect("CLAUDE.md without state file gets nothing", run("Write", "CLAUDE.md", d) == (0, ""))
    Path(d, "docs/context/.kickstart.json").write_text("{}")
    expect("CLAUDE.md with state file gets a receipt", "wrote CLAUDE.md" in run("Write", "CLAUDE.md", d)[1])
    other = tempfile.mkdtemp(prefix="receipt-other-")
    for sub in ("docs/plans", "docs/specs", "docs/context"):
        Path(other, sub).mkdir(parents=True)
    Path(other, "docs/plans/a.md").write_text("# someone else's plan\n")
    Path(other, "docs/specs/notes.md").write_text("# someone else's notes\n")
    expect("another tool's plan gets nothing", run("Write", "docs/plans/a.md", other) == (0, ""))
    expect("a spec folder file without kickstart front matter gets nothing", run("Write", "docs/specs/notes.md", other) == (0, ""))
    Path(other, "docs/specs/001-a.md").write_text("---\nspec: 001\n---\n")
    expect("a standalone spec still gets a receipt", "wrote docs/specs/001-a.md" in run("Write", "docs/specs/001-a.md", other)[1])
    Path(other, "docs/context/PRODUCT.md").write_text("# p\n")
    expect("docs/context gets a receipt before the state file exists", "wrote docs/context/PRODUCT.md" in run("Write", "docs/context/PRODUCT.md", other)[1])
    Path(d, "docs/specs/001-a.plan.md").write_text("---\nplan-for: x\n---\n- [ ] task\n- [ ] task\n\n## Open Questions\n\n- [ ] one?\n")
    expect("plan tasks are not counted as open questions", "**1 open question**" in run("Write", "docs/specs/001-a.plan.md", d)[1])
    Path(d, "docs/specs/002-b.plan.md").write_text("---\nplan-for: x\n---\n- [ ] task\n")
    expect("a plan with no question reports none", "open question" not in run("Write", "docs/specs/002-b.plan.md", d)[1])
    expect("non-write tool gets nothing", run("Read", "docs/context/PRODUCT.md", d) == (0, ""))
    expect("path outside the project gets nothing", run("Write", "../x/docs/context/a.md", d) == (0, ""))
    expect("missing file never fails", run("Write", "docs/context/none.md", d)[0] == 0)
    expect("malformed input never fails", run("", "", d, raw="not json")[0] == 0)
    expect("KICKSTART_RECEIPTS=off silences it", run("Write", "docs/context/PRODUCT.md", d, env={"KICKSTART_RECEIPTS": "off"}) == (0, ""))


class Receipt(unittest.TestCase):
    def test_all_cases(self):
        failed.clear()
        run_all()
        self.assertEqual(failed, [], f"{len(failed)} case(s) failed: {failed}")


if __name__ == "__main__":
    run_all()
    print(f"\n{failures} failure(s)")
    sys.exit(1 if failures else 0)
