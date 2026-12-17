"""Stream source CSV archives, validate, persist clean facts and export SQL marts."""
import argparse
import csv
import hashlib
import io
import json
import sqlite3
import zipfile
from collections import Counter
from datetime import datetime
from pathlib import Path

from src.demo import generate
from src.download import MONTHS

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = {"ride_id", "rideable_type", "started_at", "ended_at", "member_casual"}
BIKES = {"classic_bike", "electric_bike", "docked_bike"}
COLUMNS = ("ride_id", "rider_type", "bike_type", "started_at", "duration_seconds",
           "month", "weekday", "hour", "weekend", "missing_station")


def normalize(row):
    """Return fact or mutually exclusive rejection reason (first match wins)."""
    ride_id = (row.get("ride_id") or "").strip()
    rider = (row.get("member_casual") or "").strip()
    bike = (row.get("rideable_type") or "").strip()
    if not ride_id:
        return None, "missing_id"
    if rider not in {"member", "casual"} or bike not in BIKES:
        return None, "invalid_category"
    try:
        start = datetime.fromisoformat(row.get("started_at") or "")
        end = datetime.fromisoformat(row.get("ended_at") or "")
        if start.tzinfo is not None or end.tzinfo is not None:
            raise ValueError("Expected naive local timestamp")
        duration = (end - start).total_seconds()
    except (TypeError, ValueError):
        return None, "invalid_timestamp"
    if start.year != 2023:
        return None, "outside_period"
    if not 60 <= duration <= 86400:
        return None, "duration_out_of_range"
    missing_station = int(not ((row.get("start_station_name") or "").strip()
                               and (row.get("end_station_name") or "").strip()))
    return (ride_id, rider, bike, start.isoformat(sep=" "), duration,
            start.strftime("%Y-%m"), start.weekday() + 1, start.hour,
            int(start.weekday() >= 5), missing_station), None


def _csv_rows(stream):
    reader = csv.DictReader(stream)
    if not REQUIRED.issubset(reader.fieldnames or []):
        raise ValueError(f"Missing required columns: {REQUIRED - set(reader.fieldnames or [])}")
    yield from reader


def source_rows(path):
    if path.suffix == ".zip":
        with zipfile.ZipFile(path) as archive:
            names = [n for n in archive.namelist()
                     if n.lower().endswith(".csv") and not n.startswith("__MACOSX/")
                     and not Path(n).name.startswith(".")]
            if len(names) != 1:
                raise ValueError(f"Expected one trip CSV in {path.name}, got {names}")
            with archive.open(names[0]) as raw, io.TextIOWrapper(raw, encoding="utf-8-sig", newline="") as f:
                yield from _csv_rows(f)
    else:
        with path.open(encoding="utf-8-sig", newline="") as f:
            yield from _csv_rows(f)


def export_csv(conn, query, target):
    cursor = conn.execute(query)
    with target.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([c[0] for c in cursor.description])
        writer.writerows(cursor)


def run(paths, out, mode):
    if mode not in {"demo", "real"}:
        raise ValueError("Invalid data mode")
    paths = list(paths)
    if not paths:
        raise ValueError("No input files")
    out.mkdir(parents=True, exist_ok=True)
    # Transactional staging: failed ingestion never replaces a completed database.
    db = out / "rides.sqlite"
    staging = out / "rides.staging.sqlite"
    staging.unlink(missing_ok=True)
    quality = Counter()
    files = []
    try:
        with sqlite3.connect(staging) as conn:
            conn.execute("""CREATE TABLE rides (
                ride_id TEXT PRIMARY KEY NOT NULL, rider_type TEXT NOT NULL,
                bike_type TEXT NOT NULL, started_at TEXT NOT NULL,
                duration_seconds REAL NOT NULL CHECK(duration_seconds BETWEEN 60 AND 86400),
                month TEXT NOT NULL, weekday INTEGER NOT NULL CHECK(weekday BETWEEN 1 AND 7),
                hour INTEGER NOT NULL CHECK(hour BETWEEN 0 AND 23),
                weekend INTEGER NOT NULL CHECK(weekend IN (0,1)),
                missing_station INTEGER NOT NULL CHECK(missing_station IN (0,1)))""")
            for path in paths:
                counts = Counter()
                with path.open("rb") as f:
                    digest = hashlib.file_digest(f, "sha256").hexdigest()
                for row in source_rows(path):
                    counts["input"] += 1
                    fact, reason = normalize(row)
                    if reason:
                        counts[reason] += 1
                        continue
                    try:
                        conn.execute("INSERT INTO rides VALUES (?,?,?,?,?,?,?,?,?,?)", fact)
                    except sqlite3.IntegrityError:
                        if conn.execute("SELECT 1 FROM rides WHERE ride_id=?", (fact[0],)).fetchone():
                            counts["duplicate_id"] += 1
                        else:
                            raise
                    else:
                        counts["accepted"] += 1
                quality.update(counts)
                files.append({"file": path.name, "sha256": digest, "counts": dict(counts)})
            actual = conn.execute("SELECT COUNT(*) FROM rides").fetchone()[0]
            if actual == 0 or actual != quality["accepted"]:
                raise ValueError("No valid trips or failed count reconciliation")
            if quality["input"] != sum(v for k, v in quality.items() if k != "input"):
                raise ValueError("Quality reconciliation failed")
            conn.execute("CREATE INDEX ix_rides_marts ON rides(rider_type, month)")
            for query in sorted((ROOT / "sql").glob("*.sql")):
                export_csv(conn, query.read_text(encoding="utf-8"), out / f"{query.stem}.csv")
            export_csv(conn, "SELECT * FROM rides ORDER BY ride_id", out / "clean_rides.csv")
            coverage = [r[0] for r in conn.execute("SELECT DISTINCT month FROM rides ORDER BY month")]
            missing = conn.execute("SELECT SUM(missing_station) FROM rides").fetchone()[0]
        staging.replace(db)
    finally:
        staging.unlink(missing_ok=True)
    report = {"mode": mode, "synthetic": mode == "demo", "counts": dict(quality),
              "rejected": quality["input"] - quality["accepted"], "missing_station_accepted": missing,
              "observed_months": coverage, "files": files}
    (out / "quality.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k != "files"}, indent=2))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=["demo", "real"], default="demo")
    parser.add_argument("--raw", type=Path, default=Path("data/raw"))
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    out = args.out or Path("outputs") / args.mode
    if args.mode == "demo":
        raw = out / "synthetic_trips.csv"
        generate(raw)
        paths = [raw]
    else:
        paths = [args.raw / f"{month}-divvy-tripdata.zip" for month in MONTHS]
        if any(not p.is_file() for p in paths):
            parser.error("All 12 archives required; run python -m src.download first.")
    run(paths, out, args.mode)


if __name__ == "__main__":
    main()
