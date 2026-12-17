import csv
import json
import sqlite3
import tempfile
import unittest
import zipfile
from pathlib import Path

from src.demo import generate
from src.pipeline import normalize, run, source_rows


def row(**overrides):
    value = dict(ride_id="r1", member_casual="member", rideable_type="classic_bike",
                 started_at="2023-01-02 10:00:00", ended_at="2023-01-02 10:15:00",
                 start_station_name="A", end_station_name="B")
    return value | overrides


class TestPipeline(unittest.TestCase):
    def test_valid_features(self):
        fact, reason = normalize(row())
        self.assertIsNone(reason)
        self.assertEqual(fact[4:], (900, "2023-01", 1, 10, 0, 0))

    def test_missing_id(self):
        self.assertEqual(normalize(row(ride_id=" "))[1], "missing_id")

    def test_bad_category(self):
        self.assertEqual(normalize(row(member_casual="unknown"))[1], "invalid_category")
        self.assertEqual(normalize(row(rideable_type="unknown"))[1], "invalid_category")

    def test_bad_timestamp(self):
        self.assertEqual(normalize(row(started_at="foo"))[1], "invalid_timestamp")
        self.assertEqual(normalize(row(started_at="2023-01-02T10:00:00+00:00"))[1], "invalid_timestamp")

    def test_duration_limits(self):
        self.assertEqual(normalize(row(ended_at="2023-01-02 09:59:59"))[1], "duration_out_of_range")
        self.assertEqual(normalize(row(ended_at="2023-01-02 10:00:59"))[1], "duration_out_of_range")
        self.assertIsNone(normalize(row(ended_at="2023-01-02 10:01:00"))[1])
        self.assertIsNone(normalize(row(ended_at="2023-01-03 10:00:00"))[1])
        self.assertEqual(normalize(row(ended_at="2023-01-03 10:00:01"))[1], "duration_out_of_range")

    def test_date_scope(self):
        self.assertEqual(normalize(row(started_at="2022-12-31 10:00:00"))[1], "outside_period")

    def test_missing_station_not_rejected(self):
        fact, reason = normalize(row(end_station_name=None))
        self.assertIsNone(reason)
        self.assertEqual(fact[-1], 1)

    def test_weekend(self):
        fact, _ = normalize(row(started_at="2023-01-08 10:00:00", ended_at="2023-01-08 10:10:00"))
        self.assertEqual((fact[6], fact[8]), (7, 1))

    def test_schema(self):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / "bad.csv"
            p.write_text("wrong\nx\n")
            with self.assertRaises(ValueError):
                list(source_rows(p))

    def test_archive_and_mac_metadata(self):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / "data.zip"
            with zipfile.ZipFile(p, "w") as z:
                z.writestr("trips.csv", "ride_id,rideable_type,started_at,ended_at,member_casual\na,classic_bike,2023-01-01 12:00:00,2023-01-01 12:10:00,member\n")
                z.writestr("__MACOSX/._trips.csv", "garbage")
            self.assertEqual(len(list(source_rows(p))), 1)

    def test_demo_pipeline_reconciles_and_reruns(self):
        with tempfile.TemporaryDirectory() as t:
            base = Path(t)
            source = base / "demo.csv"
            generate(source, size=120)
            out = base / "out"
            first = run([source], out, "demo")
            second = run([source], out, "demo")
            self.assertEqual(first, second)
            self.assertEqual(first["counts"]["input"], 124)
            self.assertEqual(first["counts"]["accepted"], 120)
            self.assertEqual(first["counts"]["duplicate_id"], 1)
            self.assertEqual(first["rejected"], 4)
            with sqlite3.connect(out / "rides.sqlite") as db:
                self.assertEqual(db.execute("SELECT COUNT(DISTINCT ride_id) FROM rides").fetchone()[0], 120)
            for file in sorted(out.glob("0*.csv")):
                with file.open() as f:
                    self.assertEqual(sum(int(r["trips"]) for r in csv.DictReader(f)), 120)
            with (out / "01_rider_summary.csv").open() as f:
                self.assertAlmostEqual(sum(float(r["trip_share_pct"]) for r in csv.DictReader(f)), 100, places=3)
            self.assertTrue(json.loads((out / "quality.json").read_text())["synthetic"])

    def test_deduplicates_across_files(self):
        with tempfile.TemporaryDirectory() as t:
            base = Path(t)
            p = base / "demo.csv"
            generate(p, size=24)
            report = run([p, p], base / "out", "demo")
            self.assertEqual(report["counts"]["accepted"], 24)
            self.assertEqual(report["counts"]["duplicate_id"], 26)

    def test_reject_empty_result(self):
        with tempfile.TemporaryDirectory() as t:
            base = Path(t)
            p = base / "empty.csv"
            p.write_text("ride_id,rideable_type,started_at,ended_at,member_casual\n")
            with self.assertRaises(ValueError):
                run([p], base / "out", "demo")


if __name__ == "__main__":
    unittest.main()
