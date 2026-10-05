"""CSV leaderboard storage for pit reaction rounds."""
import csv
import math
import os
import statistics
import time

FIELDS = ["timestamp", "player", "reaction_ms", "valid", "reason", "target"]

def append_result(path, player, reaction_ms, valid, reason, target, now_s=None):
    if not isinstance(player, str) or not player.strip():
        raise ValueError("player name is required")
    if isinstance(reaction_ms, bool) or not isinstance(reaction_ms, int) or reaction_ms < 0:
        raise ValueError("reaction_ms must be a non-negative integer")
    stamp = time.time() if now_s is None else now_s
    if isinstance(stamp, bool) or not isinstance(stamp, (int, float)) or not math.isfinite(stamp):
        raise ValueError("now_s must be finite")
    parent = os.path.dirname(os.path.abspath(path))
    os.makedirs(parent, exist_ok=True)
    new_file = not os.path.exists(path) or os.path.getsize(path) == 0
    with open(path, "a", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=FIELDS)
        if new_file:
            writer.writeheader()
        writer.writerow({"timestamp": int(stamp), "player": player.strip(), "reaction_ms": reaction_ms,
                         "valid": "1" if valid else "0", "reason": str(reason), "target": str(target)})

def load_results(path):
    if not os.path.exists(path):
        return []
    rows = []
    with open(path, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        if not reader.fieldnames or any(col not in reader.fieldnames for col in FIELDS):
            raise ValueError("score file is missing required columns")
        for row in reader:
            try:
                rows.append({"timestamp": int(row["timestamp"]), "player": str(row["player"]),
                             "reaction_ms": int(row["reaction_ms"]),
                             "valid": str(row["valid"]).strip().lower() in ("1", "true", "yes"),
                             "reason": str(row["reason"]), "target": str(row["target"])})
            except (KeyError, TypeError, ValueError):
                continue
    return rows

def summarize(rows, player=None):
    scoped = [r for r in rows if player is None or r["player"] == player]
    valid = sorted(r["reaction_ms"] for r in scoped if r["valid"] and r["reaction_ms"] >= 0)
    return {"attempts": len(scoped), "valid": len(valid), "fouls": len(scoped) - len(valid),
            "best_ms": valid[0] if valid else None,
            "median_ms": round(statistics.median(valid), 1) if valid else None,
            "avg_ms": round(sum(valid) / float(len(valid)), 1) if valid else None}
