"""Run the six SQL marts in DuckDB and reconcile every cell with SQLite."""
import argparse
import csv
import json
import math
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]


def validate(source: Path, out: Path) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    quality = json.loads((source / "quality.json").read_text(encoding="utf-8"))
    db = duckdb.connect(str(out / "validation.duckdb"))
    try:
        db.execute("CREATE OR REPLACE TABLE rides AS SELECT * FROM read_csv_auto(?, header=true)", [str(source / "clean_rides.csv")])
        counts = db.execute("SELECT COUNT(*), COUNT(DISTINCT ride_id) FROM rides").fetchone()
        if counts != (quality["counts"]["accepted"], quality["counts"]["accepted"]):
            raise AssertionError(f"Unexpected totals: {counts}")
        checks = []
        for query in sorted((ROOT / "sql").glob("*.sql")):
            result = db.execute(query.read_text(encoding="utf-8"))
            headers = [col[0] for col in result.description]
            values = result.fetchall()
            with (source / f"{query.stem}.csv").open(encoding="utf-8", newline="") as stream:
                reference = csv.DictReader(stream)
                if reference.fieldnames != headers:
                    raise AssertionError(f"Different headers in {query.name}")
                expected = list(reference)
            if len(values) != len(expected):
                raise AssertionError(f"Different row count in {query.name}")
            for row, expected_row in zip(values, expected):
                for name, observed in zip(headers, row):
                    target = expected_row[name]
                    if isinstance(observed, (int, float)):
                        if not math.isclose(float(observed), float(target), rel_tol=0, abs_tol=1e-7):
                            raise AssertionError(f"{query.name}/{name}: {observed} != {target}")
                    elif str(observed) != target:
                        raise AssertionError(f"{query.name}/{name}: {observed} != {target}")
            with (out / f"{query.stem}.csv").open("w", encoding="utf-8", newline="") as stream:
                writer = csv.writer(stream)
                writer.writerow(headers)
                writer.writerows(values)
            checks.append({"query": query.name, "rows": len(values), "status": "PASS"})
        report = {"engine": "DuckDB", "version": duckdb.__version__,
                  "mode": quality["mode"], "rows": counts[0], "unique_ids": counts[1],
                  "checks": checks}
        (out / "validation.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
        print(json.dumps(report, indent=2))
        return report
    finally:
        db.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=Path("outputs/demo"))
    parser.add_argument("--out", type=Path, default=Path("outputs/demo/duckdb"))
    args = parser.parse_args()
    validate(args.source, args.out)
