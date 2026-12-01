#!/usr/bin/env python3
"""Print what happened in one logged turn: skills, searches, writes, and the assistant text."""
import json
import sys

tools = {}
for line in open(sys.argv[1]):
    try:
        e = json.loads(line)
    except ValueError:
        continue
    kind = e.get("type")
    if kind == "assistant":
        for b in e["message"]["content"]:
            if b["type"] == "text" and b["text"].strip():
                print("\n[assistant]\n" + b["text"].strip())
            elif b["type"] == "tool_use":
                name, inp = b["name"], b["input"]
                tools[name] = tools.get(name, 0) + 1
                if name == "Skill":
                    print(f"[tool] Skill -> {inp.get('skill')}")
                elif name == "WebSearch":
                    print(f"[tool] WebSearch: {inp.get('query')}")
                elif name == "WebFetch":
                    print(f"[tool] WebFetch: {inp.get('url')}")
                elif name in ("Write", "Edit"):
                    print(f"[tool] {name}: {inp.get('file_path')}")
    elif kind == "user":
        content = e["message"].get("content")
        if isinstance(content, list):
            for b in content:
                if b.get("type") == "tool_result" and b.get("is_error"):
                    print("[tool error]", str(b.get("content"))[:200])
    elif kind == "result":
        print("\n[result] %s, %s turns, $%.2f, %.0fs" % (
            e.get("subtype"), e.get("num_turns"), e.get("total_cost_usd", 0), e.get("duration_ms", 0) / 1000))
print("[tool counts]", tools)
