"""EV3 pit reaction trainer. Run on ev3dev with ev3dev2 installed."""
import os
import random
import time
from ev3dev2.button import Button
from ev3dev2.display import Display
from ev3dev2.led import Leds
from ev3dev2.sound import Sound

try:
    from reaction_trainer.core import ReactionSession, TARGETS
    from reaction_trainer.storage import append_result, load_results, summarize
except ImportError:
    from core import ReactionSession, TARGETS
    from storage import append_result, load_results, summarize

SCORE_PATH = os.environ.get("REACTION_SCORES", os.path.join(os.path.expanduser("~"), "reaction_scores.csv"))
PLAYERS = ("P1", "P2", "P3", "P4")
TARGET_LABEL = {"left": "< LEFT", "right": "RIGHT >", "enter": "ENTER"}

def show(lcd, lines):
    lcd.clear()
    for index, line in enumerate(lines[:5]):
        lcd.text_pixels(str(line)[:22], x=0, y=2 + index * 22)
    lcd.update()

def wait_release(button, timeout=1.5):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline and button.buttons_pressed:
        time.sleep(0.02)

def pick_player(button, leds, lcd):
    index = 0
    while True:
        show(lcd, ["PIT REACTION", "Player: " + PLAYERS[index], "UP/DOWN select", "ENTER arm  BACK exit"])
        leds.set_color("left", "AMBER")
        leds.set_color("right", "AMBER")
        pressed = set(button.buttons_pressed)
        if "up" in pressed:
            index = (index + 1) % len(PLAYERS)
            wait_release(button, 0.5)
        elif "down" in pressed:
            index = (index - 1) % len(PLAYERS)
            wait_release(button, 0.5)
        elif "enter" in pressed:
            wait_release(button)
            return PLAYERS[index]
        elif "back" in pressed:
            wait_release(button)
            return None
        time.sleep(0.03)

def run_round(session, player, button, leds, lcd, sound):
    now = int(time.monotonic() * 1000)
    delay, target = session.arm(player, now)
    leds.set_color("left", "AMBER")
    leds.set_color("right", "AMBER")
    show(lcd, ["PIT REACTION", "Player: " + player, "WAIT...", "Target cue: " + TARGET_LABEL[target]])
    result = None
    cue_visible = False
    while result is None:
        now = int(time.monotonic() * 1000)
        if session.update(now) and not cue_visible:
            cue_visible = True
            leds.set_color("left", "GREEN" if target in ("left", "enter") else "BLACK")
            leds.set_color("right", "GREEN" if target in ("right", "enter") else "BLACK")
            sound.beep()
            show(lcd, ["PIT REACTION", "Player: " + player, "GO! Press " + TARGET_LABEL[target]])
        pressed = set(button.buttons_pressed) & set(TARGETS)
        if pressed:
            result = session.press(now, sorted(pressed)[0])
        time.sleep(0.004)
    append_result(SCORE_PATH, result.player, result.reaction_ms, result.valid, result.reason, result.target)
    if result.valid:
        leds.set_color("left", "GREEN")
        leds.set_color("right", "GREEN")
        headline = str(result.reaction_ms) + " ms"
    else:
        leds.set_color("left", "RED")
        leds.set_color("right", "RED")
        headline = "FOUL: " + result.reason
    sound.beep()
    stats = summarize(load_results(SCORE_PATH), player)
    show(lcd, ["PIT REACTION", player + " " + headline, "best: " + str(stats["best_ms"]) + " ms",
               "median: " + str(stats["median_ms"]) + " ms",
               "valid " + str(stats["valid"]) + " fouls " + str(stats["fouls"])])
    wait_release(button, 1.2)
    time.sleep(1.4)
    return result

def main():
    button = Button()
    leds = Leds()
    lcd = Display()
    sound = Sound()
    session = ReactionSession(rng=random.Random())
    leds.all_off()
    while True:
        try:
            player = pick_player(button, leds, lcd)
            if player is None:
                leds.all_off()
                show(lcd, ["PIT REACTION", "Display idle"])
                time.sleep(0.4)
                continue
            run_round(session, player, button, leds, lcd, sound)
            session.reset()
        except OSError as exc:
            leds.all_off()
            show(lcd, ["PIT REACTION", "HARDWARE ERROR", str(exc)[:22]])
            time.sleep(1.0)

if __name__ == "__main__":
    main()
