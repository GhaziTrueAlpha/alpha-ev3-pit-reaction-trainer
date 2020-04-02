"""Pure reaction-session state machine for the EV3 pit trainer."""
from dataclasses import dataclass

TARGETS = ("left", "right", "enter")

@dataclass(frozen=True)
class RoundResult:
    player: str
    reaction_ms: int
    valid: bool
    reason: str
    target: str

class ReactionSession:
    def __init__(self, delay_ms=(1500, 3500), rng=None):
        self.delay_ms = delay_ms
        self.rng = rng or __import__("random").Random()
        self.state = "idle"
        self.player = ""
        self.target = ""
        self.go_at_ms = 0
        self.go_ms = None

    def arm(self, player, now_ms, target=None):
        if self.state not in ("idle", "done"):
            raise RuntimeError("session busy")
        self.player = player
        self.target = target or self.rng.choice(TARGETS)
        delay = self.rng.randint(self.delay_ms[0], self.delay_ms[1])
        self.go_at_ms = now_ms + delay
        self.go_ms = None
        self.state = "armed"
        return delay

    def update(self, now_ms):
        if self.state == "armed" and now_ms >= self.go_at_ms:
            self.state = "go"
            self.go_ms = now_ms
            return True
        return False

    def reset(self):
        self.state = "idle"
        self.player = ""
        self.target = ""
        self.go_at_ms = 0
        self.go_ms = None
