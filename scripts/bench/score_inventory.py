#!/usr/bin/env python3
"""Score an inventory against a hand-written ground truth: precision and recall per category.

    score_inventory.py <inventory.json> <ground-truth.json> [--json]

Both files are JSON. Items are compared as sets of normalised keys, so order and
`evidence` fields do not matter. Exit code 0 on success, 2 for unreadable input.
Standard library only.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

CATEGORIES = ("modules", "endpoints", "messaging", "stores", "http_clients", "tests")
SHOWN = 8  # how many missing and extra items to print per category


def norm_module(value) -> str:
    text = str(value or ".").strip().strip("/")
    return "." if text in ("", ".") else re.sub(r"^\./", "", text)


def norm_path(value) -> str:
    """Path parameters become `{}`, so {id}, <int:id>, :id and * compare equal."""
    text = str(value or "").strip()
    text = re.sub(r"\{[^}]*\}|<[^>]*>", "{}", text)
    parts = [("{}" if p == "*" or p.startswith(":") else p) for p in text.split("/") if p]
    return "/" + "/".join(parts)


def lower(value) -> str:
    return str(value or "").strip().lower()


KEYS = {
    "modules": lambda i: (norm_module(i.get("path")),),
    "endpoints": lambda i: (norm_module(i.get("module")), lower(i.get("method")).upper(), norm_path(i.get("path"))),
    "messaging": lambda i: (lower(i.get("kind")), lower(i.get("direction")), str(i.get("topic", "")).strip()),
    "stores": lambda i: (norm_module(i.get("module")), lower(i.get("type"))),
    # `target` is the service or host name; an inventory may call it `name`.
    "http_clients": lambda i: (norm_module(i.get("module")), lower(i.get("target") or i.get("name"))),
    "tests": lambda i: (norm_module(i.get("module")), lower(i.get("framework"))),
}


def keys_of(doc: dict, category: str) -> set[tuple]:
    items = doc.get(category, [])
    if not isinstance(items, list) or not all(isinstance(i, dict) for i in items):
        raise ValueError(f"'{category}' must be a list of objects")
    return {KEYS[category](i) for i in items}


def score(inventory: dict, truth: dict) -> dict:
    result = {}
    for category in CATEGORIES:
        predicted, expected = keys_of(inventory, category), keys_of(truth, category)
        hit = predicted & expected
        result[category] = {
            "truth": len(expected),
            "predicted": len(predicted),
            "true_positive": len(hit),
            # None, not 0 or 1: with nothing to find (or nothing reported) the ratio is undefined.
            "precision": len(hit) / len(predicted) if predicted else None,
            "recall": len(hit) / len(expected) if expected else None,
            "missing": sorted(expected - predicted),
            "extra": sorted(predicted - expected),
        }
    return result


def load(path: str) -> dict:
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise ValueError(f"cannot read {path}: {e}") from e
    if not isinstance(data, dict):
        raise ValueError(f"{path}: top level must be an object")
    return data


def fmt(value) -> str:
    return "n/a" if value is None else f"{value:.2f}"


def render(result: dict) -> str:
    lines = [f"{'category':<13}{'truth':>6}{'found':>7}{'hit':>5}{'precision':>11}{'recall':>8}"]
    for category, r in result.items():
        lines.append(f"{category:<13}{r['truth']:>6}{r['predicted']:>7}{r['true_positive']:>5}"
                     f"{fmt(r['precision']):>11}{fmt(r['recall']):>8}")
    for category, r in result.items():
        for label in ("missing", "extra"):
            if r[label]:
                shown = ", ".join("/".join(k) for k in r[label][:SHOWN])
                more = f" (+{len(r[label]) - SHOWN} more)" if len(r[label]) > SHOWN else ""
                lines.append(f"{category} {label}: {shown}{more}")
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    args = [a for a in argv[1:] if a != "--json"]
    if len(args) != 2:
        sys.stderr.write(__doc__)
        return 2
    try:
        result = score(load(args[0]), load(args[1]))
    except ValueError as e:
        sys.stderr.write(f"error: {e}\n")
        return 2
    if "--json" in argv:
        print(json.dumps({c: {k: v for k, v in r.items() if k not in ("missing", "extra")} for c, r in result.items()}, indent=2))
    else:
        print(render(result))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
