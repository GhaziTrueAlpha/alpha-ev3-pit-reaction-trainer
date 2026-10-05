import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from reaction_trainer.core import ReactionSession

class FixedRng:
    def __init__(self, delay=1000, target="left"):
        self.delay = delay
        self.target = target
    def randint(self, low, high):
        return self.delay
    def choice(self, seq):
        return self.target

class ReactionSessionTests(unittest.TestCase):
    def test_valid_reaction_time_measured_from_cue(self):
        session = ReactionSession(rng=FixedRng(1000, "left"))
        delay = session.arm("P1", 5000, target="left")
        self.assertEqual(delay, 1000)
        self.assertFalse(session.update(5999))
        self.assertTrue(session.update(6000))
        result = session.press(6238, "left")
        self.assertTrue(result.valid)
        self.assertEqual(result.reason, "ok")
        self.assertEqual(result.reaction_ms, 238)

    def test_false_start_before_cue(self):
        session = ReactionSession(rng=FixedRng(1200, "right"))
        session.arm("P2", 1000, target="right")
        result = session.press(1500, "right")
        self.assertFalse(result.valid)
        self.assertEqual(result.reason, "false_start")
        self.assertEqual(result.reaction_ms, 0)

    def test_wrong_button_after_cue(self):
        session = ReactionSession(rng=FixedRng(1000, "enter"))
        session.arm("P3", 0, target="enter")
        session.update(1000)
        result = session.press(1150, "left")
        self.assertFalse(result.valid)
        self.assertEqual(result.reason, "wrong_button")

    def test_busy_rearm_and_idle_press(self):
        session = ReactionSession(rng=FixedRng(1000, "left"))
        self.assertIsNone(session.press(10, "left"))
        session.arm("P1", 0, target="left")
        with self.assertRaises(RuntimeError):
            session.arm("P2", 10, target="right")
        session.reset()
        self.assertFalse(session.update(999999))
        self.assertEqual(session.arm("P2", 2000, target="right"), 1000)

    def test_rejects_invalid_configuration_and_inputs(self):
        for bad in ((50, 1000), (2000, 1000), (1000,), ("a", 2000)):
            with self.assertRaises(ValueError):
                ReactionSession(delay_ms=bad)
        session = ReactionSession(rng=FixedRng(1000))
        with self.assertRaises(ValueError):
            session.arm("", 0)
        with self.assertRaises(ValueError):
            session.arm("P1", 0, target="up")
        with self.assertRaises(ValueError):
            session.arm("P1", float("nan"))
        with self.assertRaises(ValueError):
            session.update(float("inf"))
