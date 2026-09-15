import os
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from reaction_trainer.storage import append_result, load_results, summarize

class StorageTests(unittest.TestCase):
    def test_round_trip_and_player_summary(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "nested", "scores.csv")
            append_result(path, "P1", 312, True, "ok", "left", now_s=10)
            append_result(path, "P2", 245, True, "ok", "enter", now_s=11)
            append_result(path, "P1", 0, False, "false_start", "right", now_s=12)
            append_result(path, "P1", 280, True, "ok", "left", now_s=13)
            rows = load_results(path)
            self.assertEqual(len(rows), 4)
            stats = summarize(rows, "P1")
            self.assertEqual(stats["attempts"], 3)
            self.assertEqual(stats["valid"], 2)
            self.assertEqual(stats["fouls"], 1)
            self.assertEqual(stats["best_ms"], 280)
            self.assertEqual(stats["median_ms"], 296.0)

    def test_missing_file_returns_empty_and_summary_none(self):
        self.assertEqual(load_results("/nonexistent/path/scores.csv"), [])
        stats = summarize([], "P9")
        self.assertIsNone(stats["best_ms"])
        self.assertEqual(stats["attempts"], 0)
