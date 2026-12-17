import csv
import tempfile
import unittest
from pathlib import Path

from src.demo import generate
from src.pipeline import run
from src.validate_duckdb import validate


class TestDuckDBParity(unittest.TestCase):
    def test_all_six_marts(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            source = base / "synthetic.csv"
            generate(source, size=120)
            run([source], base / "sqlite", "demo")
            report = validate(base / "sqlite", base / "duckdb")
            self.assertEqual(report["rows"], 120)
            self.assertEqual(report["unique_ids"], 120)
            self.assertEqual(len(report["checks"]), 6)
            self.assertTrue(all(c["status"] == "PASS" for c in report["checks"]))

    def test_tampered_reference_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            source = base / "synthetic.csv"
            generate(source, size=120)
            run([source], base / "sqlite", "demo")
            target = base / "sqlite" / "01_rider_summary.csv"
            with target.open() as f:
                reader = csv.DictReader(f)
                fields = reader.fieldnames
                rows = list(reader)
            rows[0]["trips"] = str(int(rows[0]["trips"]) + 1)
            with target.open("w", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=fields)
                writer.writeheader()
                writer.writerows(rows)
            with self.assertRaises(AssertionError):
                validate(base / "sqlite", base / "duckdb")


if __name__ == "__main__":
    unittest.main()
