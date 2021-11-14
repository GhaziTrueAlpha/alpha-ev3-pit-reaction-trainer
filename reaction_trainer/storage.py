"""CSV leaderboard storage for pit reaction rounds."""
import csv
import os
import time

FIELDS = ["timestamp", "player", "reaction_ms", "valid", "reason", "target"]

def append_result(path, player, reaction_ms, valid, reason, target, now_s=None):
    parent = os.path.dirname(os.path.abspath(path))
    os.makedirs(parent, exist_ok=True)
    new_file = not os.path.exists(path) or os.path.getsize(path) == 0
    stamp = time.time() if now_s is None else now_s
    with open(path, "a", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=FIELDS)
        if new_file:
            writer.writeheader()
        writer.writerow({"timestamp": int(stamp), "player": player, "reaction_ms": reaction_ms,
                         "valid": "1" if valid else "0", "reason": str(reason), "target": str(target)})

def load_results(path):
    if not os.path.exists(path):
        return []
    rows = []
    with open(path, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            try:
                rows.append({"timestamp": int(row["timestamp"]), "player": str(row["player"]),
                             "reaction_ms": int(row["reaction_ms"]),
                             "valid": str(row["valid"]).strip().lower() == "1",
                             "reason": str(row["reason"]), "target": str(row["target"])})
            except (KeyError, TypeError, ValueError):
                continue
    return rows
