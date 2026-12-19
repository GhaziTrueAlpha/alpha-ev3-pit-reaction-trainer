import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from reaction_trainer.core import ReactionSession
from reaction_trainer.storage import load_results, summarize
from sim.pit_sim import run_demo, simulate_round

class IntegrationTests(unittest.TestCase):
    def test_demo_rounds_and_leaderboard(self):
        results, rows, summary = run_demo()
        self.assertEqual(len(results), 5)
        self.assertEqual(len(rows), 5)
        reasons = [r.reason for r in results]
        self.assertEqual(reasons, ["ok", "ok", "false_start", "wrong_button", "ok"])
        self.assertEqual(summary["attempts"], 2)
        self.assertEqual(summary["valid"], 2)
        self.assertEqual(summary["best_ms"], 231)
        self.assertEqual(summary["median_ms"], 238.0)

    def test_early_press_is_false_start_at_any_delay(self):
        session = ReactionSession(delay_ms=(1500, 3500), rng=__import__("random").Random(5))
        go_ms, result = simulate_round(session, "P4", 1000, "right", 200, early=True)
        self.assertGreaterEqual(go_ms, 2500)
        self.assertFalse(result.valid)
        self.assertEqual(result.reason, "false_start")

    def test_wrong_button_foul_has_zero_time(self):
        session = ReactionSession(delay_ms=(1000, 1000), rng=__import__("random").Random(5))
        _, result = simulate_round(session, "P2", 0, "enter", 150, wrong="left")
        self.assertFalse(result.valid)
        self.assertEqual(result.reason, "wrong_button")
        self.assertEqual(result.reaction_ms, 0)
