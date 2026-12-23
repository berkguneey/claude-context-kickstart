#!/usr/bin/env python3
"""Score a finished headless kickoff run against what the plugin promises.

    scripts/e2e/scorecard.py <project folder> [<logs folder>]

Checks the generated documents and, when the turn logs are available, the conversation.
Exit code 1 if any check FAILs. Standard library only.
"""
import glob
import json
import os
import re
import sys

project = sys.argv[1]
logs = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.environ.get("TMPDIR", "/tmp"), "kickstart-e2e")
rows = []


def check(name, ok, detail="", warn=False):
    rows.append(("PASS" if ok else ("WARN" if warn else "FAIL"), name, detail))


def read(p):
    return open(p, encoding="utf-8").read()


def front(p):
    m = re.match(r"^---\n(.*?)\n---", read(p), re.S)
    return dict(re.findall(r"^([\w-]+):\s*(.*)$", m.group(1), re.M)) if m else {}


def lines(p):
    return len(read(p).rstrip("\n").split("\n"))


def open_questions(p):
    return len(re.findall(r"^- \[ \]", read(p), re.M))


# ---- documents
mds = [p for p in glob.glob(f"{project}/**/*.md", recursive=True) if "/node_modules/" not in p]
# Turkish proper nouns (Türkiye, Resmî Gazete) and quoted user words ("N al M öde") are
# legitimate in English documents, so look for Turkish *function words* in prose that is
# not inside quotes, code spans or URLs. A single hit is noise; two distinct ones are prose.
TR_WORDS = re.compile(r"\b(ve|bir|için|değil|ile|olarak|çünkü|ama|yok|veya|gibi|daha)\b")


def prose(text):
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    text = re.sub(r"`[^`]*`|https?://\S+|\"[^\"]*\"|“[^”]*”", "", text)
    return text


bad = [os.path.relpath(p, project) for p in mds if len(set(TR_WORDS.findall(prose(read(p))))) >= 2]
check("documents are English", not bad, ", ".join(bad[:4]))

budgets = {"PRODUCT.md": 80, "CONSTRAINTS.md": 80, "ARCHITECTURE.md": 150, "CLAUDE.md": 100}
over = []
for p in mds:
    base = os.path.basename(p)
    limit = budgets.get(base) or (60 if "/docs/adr/0" in p else 150 if "/docs/research/" in p else None)
    if limit and lines(p) > limit:
        over.append(f"{os.path.relpath(p, project)} {lines(p)}>{limit}")
check("line budgets", not over, "; ".join(over))

ctx = sorted(glob.glob(f"{project}/docs/context/*.md"))
wrong = [os.path.basename(p) for p in ctx if front(p).get("status") == "confirmed" and open_questions(p)]
check("no 'confirmed' document with open questions", not wrong, ", ".join(wrong))

state_p = f"{project}/docs/context/.kickstart.json"
if os.path.exists(state_p):
    derived = sum(open_questions(p) for p in ctx)
    stated = json.load(open(state_p)).get("open_questions")
    check("state open_questions equals the derived count", derived == stated, f"derived {derived}, state {stated}")
else:
    check("state file exists", False)

long_lists = [f"{os.path.basename(p)} {open_questions(p)}" for p in ctx if open_questions(p) > 8]
check("at most 8 open questions per document", not long_lists, "; ".join(long_lists), warn=True)

dossiers = sorted(glob.glob(f"{project}/docs/research/*.md"))
if dossiers:  # research is opt-in since 0.3.0
    check("research dossiers on disk", len(dossiers) >= 1, f"{len(dossiers)} found", warn=True)
    check("a regulation dossier exists", any(re.search(r"regul|legal|compliance", os.path.basename(p) + front(p).get("topic", ""), re.I) for p in dossiers),
          "unknown jurisdiction is not a reason to skip it", warn=True)
    check("dossiers state what was and was not read",
          all("## Method and limits" in read(p) and "## What the sources do not say" in read(p) for p in dossiers) if dossiers else False)

    # ---- conversation

turns = sorted(glob.glob(f"{logs}/turn*.jsonl"), key=lambda p: int(re.search(r"turn(\d+)", p).group(1)))
if turns:
    searches = fetches = tagged = messages = 0
    receipt_problems = []
    for tp in turns:
        texts, wrote = [], set()
        hook_receipts = 0
        for line in open(tp):
            try:
                e = json.loads(line)
            except ValueError:
                continue
            if e.get("type") == "system" and e.get("subtype") == "informational":
                # The plugin's PostToolUse receipt hook arrives as an informational message.
                hook_receipts += len(re.findall(r"kickstart ▸ wrote", e.get("content", "")))
                continue
            if e.get("type") != "assistant":
                continue
            for b in e["message"]["content"]:
                if b["type"] == "text" and b["text"].strip():
                    texts.append(b["text"].strip())
                elif b["type"] == "tool_use":
                    if b["name"] == "WebSearch":
                        searches += 1
                    elif b["name"] == "WebFetch":
                        fetches += 1
                    elif b["name"] == "Write":
                        path = b["input"].get("file_path", "")
                        if path.endswith(".md") and not path.endswith("README.md"):
                            wrote.add(path)
        # Narration between tool calls may omit the tag; the message that ends a turn must carry it.
        if texts:
            messages += 1
            tagged += 1 if texts[-1].lstrip("`").startswith("kickstart") else 0
        receipts = hook_receipts + sum(len(re.findall(r"kickstart ▸ wrote", t)) for t in texts)
        if wrote and receipts < len(wrote):
            receipt_problems.append(f"{os.path.basename(tp)[:-6]} wrote {len(wrote)}, receipts {receipts}")
    check("receipt for every document written", not receipt_problems, "; ".join(receipt_problems))
    check("the message ending each turn starts with the tag", messages and tagged == messages, f"{tagged}/{messages}")
    check("no web research unless a dossier was asked for", bool(dossiers) or not (searches or fetches),
          f"{searches} searches, {fetches} pages")
    check("user replies for the kickoff (target 2 or fewer)", len(turns) - 1 <= 2, f"{len(turns) - 1} replies after the first prompt", warn=True)
else:
    check("turn logs found", False, f"nothing under {logs}", warn=True)

width = max(len(r[1]) for r in rows)
for status, name, detail in rows:
    print(f"{status:4}  {name:<{width}}  {detail}")
fails = sum(1 for r in rows if r[0] == "FAIL")
print(f"\n{fails} FAIL, {sum(1 for r in rows if r[0] == 'WARN')} WARN")
sys.exit(1 if fails else 0)
