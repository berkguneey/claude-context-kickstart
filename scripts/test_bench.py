#!/usr/bin/env python3
"""Tests for scripts/bench: the scorer and the corpus files. Standard library only."""
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

BENCH = Path(__file__).resolve().parent / "bench"
spec = importlib.util.spec_from_file_location("score_inventory", BENCH / "score_inventory.py")
scorer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scorer)

TRUTH = {
    "modules": [{"path": "."}],
    "endpoints": [{"module": ".", "method": "GET", "path": "/owners/{id}"}, {"module": ".", "method": "POST", "path": "/owners"}],
    "messaging": [],
    "stores": [{"module": ".", "type": "postgresql"}],
    "http_clients": [],
    "tests": [{"module": ".", "framework": "junit5"}],
}


class Scorer(unittest.TestCase):
    def test_perfect_inventory(self):
        r = scorer.score(json.loads(json.dumps(TRUTH)), TRUTH)
        self.assertEqual((r["endpoints"]["precision"], r["endpoints"]["recall"]), (1.0, 1.0))
        self.assertEqual(r["endpoints"]["missing"] + r["endpoints"]["extra"], [])

    def test_empty_inventory_has_zero_recall_and_undefined_precision(self):
        r = scorer.score({}, TRUTH)
        self.assertEqual(r["endpoints"]["recall"], 0.0)
        self.assertIsNone(r["endpoints"]["precision"])
        self.assertEqual(len(r["endpoints"]["missing"]), 2)

    def test_extra_items_lower_precision_only(self):
        inv = json.loads(json.dumps(TRUTH))
        inv["endpoints"].append({"module": ".", "method": "DELETE", "path": "/owners"})
        r = scorer.score(inv, TRUTH)
        self.assertAlmostEqual(r["endpoints"]["precision"], 2 / 3)
        self.assertEqual(r["endpoints"]["recall"], 1.0)
        self.assertEqual(r["endpoints"]["extra"], [(".", "DELETE", "/owners")])

    def test_missing_items_lower_recall_only(self):
        inv = json.loads(json.dumps(TRUTH))
        inv["endpoints"].pop()
        r = scorer.score(inv, TRUTH)
        self.assertEqual(r["endpoints"]["precision"], 1.0)
        self.assertEqual(r["endpoints"]["recall"], 0.5)

    def test_empty_truth_category_has_undefined_recall(self):
        inv = json.loads(json.dumps(TRUTH))
        inv["messaging"] = [{"kind": "kafka", "direction": "consume", "topic": "t"}]
        r = scorer.score(inv, TRUTH)
        self.assertIsNone(r["messaging"]["recall"])
        self.assertEqual(r["messaging"]["precision"], 0.0)

    def test_path_parameter_spellings_are_equal(self):
        for spelling in ("/owners/{ownerId}", "/owners/<int:id>", "/owners/:id", "/owners/*", "owners/{x}/"):
            self.assertEqual(scorer.norm_path(spelling), "/owners/{}", spelling)

    def test_method_case_and_module_spelling_do_not_matter(self):
        inv = {"endpoints": [{"module": "./", "method": "get", "path": "/owners/{x}"}]}
        r = scorer.score(inv, TRUTH)
        self.assertEqual(r["endpoints"]["true_positive"], 1)

    def test_malformed_input_is_rejected(self):
        with self.assertRaises(ValueError):
            scorer.score({"endpoints": "nope"}, TRUTH)


class Cli(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, str(BENCH / "score_inventory.py"), *args], capture_output=True, text=True)

    def test_unreadable_file_exits_2(self):
        r = self.run_cli("/nonexistent.json", "/nonexistent.json")
        self.assertEqual(r.returncode, 2)
        self.assertIn("error:", r.stderr)

    def test_report_prints_a_row_per_category(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d, "t.json")
            p.write_text(json.dumps(TRUTH))
            r = self.run_cli(str(p), str(p))
        self.assertEqual(r.returncode, 0)
        for category in scorer.CATEGORIES:
            self.assertIn(category, r.stdout)


class CorpusFiles(unittest.TestCase):
    def test_corpus_is_pinned_and_licensed(self):
        corpus = json.loads((BENCH / "corpus.json").read_text())
        self.assertEqual(len(corpus["repos"]), 3)
        for repo in corpus["repos"]:
            self.assertRegex(repo["commit"], r"^[0-9a-f]{40}$", repo["name"])
            self.assertTrue(repo["license"], repo["name"])
            self.assertTrue((BENCH / repo["ground_truth"]).is_file(), repo["name"])

    def test_ground_truth_scores_itself_perfectly(self):
        for path in sorted((BENCH / "ground-truth").glob("*.json")):
            truth = json.loads(path.read_text())
            r = scorer.score(truth, truth)
            for category, row in r.items():
                self.assertEqual(row["missing"] + row["extra"], [], f"{path.name} {category}")

    def test_ground_truth_has_no_duplicate_items(self):
        for path in sorted((BENCH / "ground-truth").glob("*.json")):
            truth = json.loads(path.read_text())
            for category in scorer.CATEGORIES:
                items = truth.get(category, [])
                keys = [scorer.KEYS[category](i) for i in items]
                self.assertEqual(len(keys), len(set(keys)), f"{path.name} {category} has duplicates")


if __name__ == "__main__":
    unittest.main()
