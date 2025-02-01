"""Scripted reaction rounds and CSV leaderboard demo."""
import os
import pathlib
import random
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from reaction_trainer.core import ReactionSession
from reaction_trainer.storage import append_result, load_results, summarize

def simulate_round(session, player, start_ms, target, press_delay_ms, wrong=None, early=False):
    delay = session.arm(player, start_ms, target=target)
    go_ms = start_ms + delay
    if early:
        return go_ms, session.press(start_ms + min(200, max(1, delay // 2)), target)
    session.update(go_ms)
    return go_ms, session.press(go_ms + press_delay_ms, wrong or target)

def run_demo():
    session = ReactionSession(rng=random.Random(11))
    now = 0
    script = [("P1", "left", 312, None, False), ("P2", "enter", 245, None, False),
              ("P1", "right", 0, None, True), ("P3", "right", 198, "left", False),
              ("P2", "enter", 231, None, False)]
    results = []
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "scores.csv")
        for player, target, press_ms, wrong, early in script:
            go_ms, result = simulate_round(session, player, now, target, press_ms, wrong=wrong, early=early)
            append_result(path, result.player, result.reaction_ms, result.valid, result.reason,
                          result.target, now_s=1000 + now // 1000)
            results.append(result)
            session.reset()
            now = go_ms + 3000
        rows = load_results(path)
        return results, rows, summarize(rows, "P2")

if __name__ == "__main__":
    results, rows, summary = run_demo()
    for item in results:
        print(item.player, item.target, item.reason, item.reaction_ms, item.valid)
    print("rows", len(rows), "P2", summary)
