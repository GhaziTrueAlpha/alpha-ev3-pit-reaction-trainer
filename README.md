# EV3 Pit-Display Reaction Trainer

FLL and WRO pits lack a fair, repeatable reaction trainer that also records fouls. This ev3dev2 app turns the EV3 brick into a randomized start-light rig, catches false starts and wrong-button fouls, times reactions to the millisecond, and keeps a CSV leaderboard on the brick.

**Stack:** Robotics - LEGO EV3  
**Edition:** Public  
**Maintainer:** Alpha Insiders

## Features
- Randomized arm delay with false-start detection and random left, right, or enter cues
- Millisecond reaction timing with wrong-button fouls and LED cue feedback
- Per-player CSV leaderboard with best, median, average, and foul counts
- Scripted round simulator and pure state-machine unit tests for offline verification

## Quick start
```bash
Deploy to ev3dev with ev3dev2 installed, then run python3 reaction_trainer/main.py on the brick. Choose P1-P4 with Up/Down, press Enter to arm, and hit the lit button when the cue turns green. Offline: python3 sim/pit_sim.py and python3 -m unittest discover -s tests.
```

## Project layout
- `CHANGELOG.md`
- `LICENSE`
- `README.md`
- `VERSION`
- `docs/DEVLOG.md`
- `reaction_trainer/__init__.py`
- `reaction_trainer/core.py`
- `reaction_trainer/main.py`
- `reaction_trainer/storage.py`
- `sim/__init__.py`
- `sim/pit_sim.py`
- `tests/test_core.py`
- `tests/test_integration.py`
- `tests/test_storage.py`

## Versioning
This repository follows a versioned commit timeline: each commit in the history records a concrete milestone, starting from 0.1.0 up to v1.0.0. See `CHANGELOG.md` for the full release timeline.

## License
MIT © 2026 Alpha Insiders
