#!/usr/bin/env python3
"""PostToolUse hook: print the kickstart receipt for a context document that was just written.

Why a hook: the receipt line is an instruction in every skill, and in two live runs the model
skipped it for 12 of 12 documents. A hook does not forget. It only reports (read-only, no
network, exit 0 always) and fails open: any problem prints nothing.

Output is one JSON object with `systemMessage`, which Claude Code shows to the user.
Standard library only.
"""
from __future__ import annotations

import json
import os
import re
import sys

# Documents this plugin writes. Other tools use docs/adr and docs/specs too, so without the kickstart
# state file only docs/context and files with this plugin's front matter count, and CLAUDE.md never does.
DOC_DIRS = ("docs/context/", "docs/adr/", "docs/research/", "docs/specs/")
OWN_KEYS = re.compile(r"^(?:doc|spec|plan-for|contract-for|deciders|topic):", re.M)


def main() -> None:
    if os.environ.get("KICKSTART_RECEIPTS") == "off":
        return
    try:
        data = json.load(sys.stdin)
    except ValueError:
        return
    if data.get("tool_name") not in ("Write", "Edit", "MultiEdit"):
        return
    path = (data.get("tool_input") or {}).get("file_path") or ""
    cwd = data.get("cwd") or os.getcwd()
    if not path.endswith(".md"):
        return
    full = path if os.path.isabs(path) else os.path.join(cwd, path)
    try:
        rel = os.path.relpath(full, cwd).replace(os.sep, "/")
    except ValueError:
        return
    if rel.startswith(".."):
        return
    in_docs = rel.startswith(DOC_DIRS)
    has_state = os.path.exists(os.path.join(cwd, "docs/context/.kickstart.json"))
    is_claude_md = rel == "CLAUDE.md" and has_state
    if not (in_docs or is_claude_md):
        return
    try:
        with open(full, encoding="utf-8") as fh:
            text = fh.read()
    except OSError:
        return
    front = text.split("---", 2)[1] if text.startswith("---") and text.count("---") > 1 else ""
    if not (has_state or rel.startswith("docs/context/") or OWN_KEYS.search(front)):
        return
    lines = len(text.rstrip("\n").split("\n"))
    # An unticked checkbox is an Open Question, the same count the state file uses. In a plan the
    # checkboxes are tasks, so only its Open Questions section counts.
    counted = text
    if rel.endswith(".plan.md"):
        section = re.search(r"^## Open Questions[^\n]*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
        counted = section.group(1) if section else ""
    open_qs = len(re.findall(r"^- \[ \]", counted, re.M))
    tail = f" · **{open_qs} open question{'s' if open_qs != 1 else ''}**" if open_qs or in_docs and rel.startswith("docs/context/") else ""
    msg = f"`kickstart ▸ wrote {rel}` {lines} lines{tail}"
    print(json.dumps({"systemMessage": msg}, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except Exception:  # fail open: a receipt is never worth breaking a write
        pass
    sys.exit(0)
