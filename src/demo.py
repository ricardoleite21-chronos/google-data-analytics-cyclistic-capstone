"""Deterministic synthetic trips; never present as Divvy observations."""
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

FIELDS = ["ride_id", "rideable_type", "started_at", "ended_at",
          "start_station_name", "end_station_name", "member_casual"]


def generate(path: Path, seed: int = 42, size: int = 3600) -> None:
    rng = random.Random(seed)
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = []
    for i in range(size):
        month = (i % 12) + 1
        member = "member" if rng.random() < (0.72 if month in (1, 2, 12) else 0.53) else "casual"
        day = rng.randint(1, 28)
        hour = rng.choice([7, 8, 9, 16, 17, 18]) if member == "member" else rng.randint(10, 20)
        start = datetime(2023, month, day, hour, rng.randrange(60))
        duration = rng.randint(5, 38) if member == "member" else rng.randint(12, 80)
        rows.append([f"demo-{i:06}", rng.choice(["classic_bike", "electric_bike"]),
                     start.isoformat(sep=" "), (start + timedelta(minutes=duration)).isoformat(sep=" "),
                     rng.choice(["Estação A", "Estação B", ""]), "Estação C", member])
    rows.extend([rows[0], ["bad-date", "classic_bike", "bad", "bad", "", "", "member"],
                 ["short", "classic_bike", "2023-01-01 10:00:00",
                  "2023-01-01 10:00:20", "", "", "casual"],
                 ["bad-category", "classic_bike", "2023-01-01 10:00:00",
                  "2023-01-01 10:30:00", "", "", "other"]])
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(FIELDS)
        writer.writerows(rows)
