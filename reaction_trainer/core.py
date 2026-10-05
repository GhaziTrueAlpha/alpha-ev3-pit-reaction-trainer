"""Pure reaction-session state machine for the EV3 pit trainer."""
from dataclasses import dataclass
import math
import random

TARGETS = ("left", "right", "enter")

@dataclass(frozen=True)
class RoundResult:
    player: str
    reaction_ms: int
    valid: bool
    reason: str
    target: str

def _check_time(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError("time must be a finite number")
    return value

class ReactionSession:
    def __init__(self, delay_ms=(1500, 3500), rng=None):
        if len(delay_ms) != 2 or any(isinstance(v, bool) or not isinstance(v, int) for v in delay_ms):
            raise ValueError("delay_ms must contain two integers")
        low, high = delay_ms
        if low < 100 or high < low:
            raise ValueError("delay_ms must satisfy 100 <= low <= high")
        self.delay_ms = (low, high)
        self.rng = rng or random.Random()
        self.state = "idle"
        self.player = ""
        self.target = ""
        self.go_at_ms = 0
        self.go_ms = None

    def arm(self, player, now_ms, target=None):
        if self.state not in ("idle", "done"):
            raise RuntimeError("session busy")
        _check_time(now_ms)
        if not isinstance(player, str) or not player.strip():
            raise ValueError("player name is required")
        chosen = target or self.rng.choice(TARGETS)
        if chosen not in TARGETS:
            raise ValueError("unknown target: " + str(chosen))
        self.player = player.strip()
        self.target = chosen
        delay = self.rng.randint(self.delay_ms[0], self.delay_ms[1])
        self.go_at_ms = now_ms + delay
        self.go_ms = None
        self.state = "armed"
        return delay

    def update(self, now_ms):
        _check_time(now_ms)
        if self.state == "armed" and now_ms >= self.go_at_ms:
            self.state = "go"
            self.go_ms = now_ms
            return True
        return False

    def press(self, now_ms, button):
        _check_time(now_ms)
        if self.state == "armed":
            self.state = "done"
            return RoundResult(self.player, 0, False, "false_start", self.target)
        if self.state == "go":
            self.state = "done"
            if button != self.target:
                return RoundResult(self.player, 0, False, "wrong_button", self.target)
            return RoundResult(self.player, max(0, int(round(now_ms - self.go_ms))), True, "ok", self.target)
        return None

    def reset(self):
        self.state = "idle"
        self.player = ""
        self.target = ""
        self.go_at_ms = 0
        self.go_ms = None
