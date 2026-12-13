"""Contrats des nouveaux lots : provenance, absences et interprétation temporelle."""
import io
import json
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch

import duckdb
from openpyxl import Workbook

from scripts.ingestion import build_source_staging as staging
from scripts.ingestion.build_ofen_production import CATEGORIES, transform
from scripts.ingestion.pronovo_views import register
from scripts.ingestion import build_world_bank


class ProductionTests(unittest.TestCase):
    def payload(self, dates=("2026-12-09", "2026-12-10")):
        rows = ["Datum,Energietraeger,Produktion_GWh"]
        rows += [f"{day},{category},{'' if category == 'Speicherkraft' else '-1.2'}"
                 for day in dates for category in sorted(CATEGORIES)]
        return ("\n".join(rows) + "\n").encode()

    def test_future_and_missing_never_become_observed_or_zero(self):
        rows = transform(self.payload(), "test-hash").to_pylist()
        self.assertEqual(len(rows), 12)
        self.assertEqual(sum(r["after_audit_reference"] for r in rows), 6)
        self.assertEqual(sum(r["missing_value"] for r in rows), 2)
        self.assertTrue(all(r["production_gwh"] is None for r in rows if r["missing_value"]))
        self.assertTrue(all(r["data_type"] == "published_unqualified" and r["available_at"] is None for r in rows))
        self.assertEqual(rows[0]["source_row"], 2)
        self.assertEqual(rows[0]["production_gwh"], -1.2)

    def test_duplicate_gap_invalid_date_and_nonfinite_fail(self):
        for raw in [self.payload(("2026-12-09", "2026-12-09")),
                    self.payload(("2026-12-09", "2026-12-11")),
                    self.payload().replace(b"2026-12-09", b"2026-12-9"),
                    self.payload().replace(b"-1.2", b"inf", 1)]:
            with self.subTest(raw=raw[:50]), self.assertRaises(ValueError):
                transform(raw, "hash")


class StagingTests(unittest.TestCase):
    def test_coordinates_and_native_types_in_shifted_sheet(self):
        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "Shifted"
        sheet.cell(3, 3, "CH")
        sheet.cell(4, 3, date(2026, 12, 9))
        sheet.cell(4, 4, 0)
        stream = io.BytesIO()
        workbook.save(stream)
        rows = list(staging.source_rows(Path("data/raw/ofs/test.xlsx"), stream.getvalue(), "hash"))
        self.assertEqual((rows[2]["source_row"], rows[2]["first_column"]), (3, 1))
        self.assertEqual(json.loads(rows[2]["values_json"])[2], "CH")
        self.assertEqual(json.loads(rows[3]["values_json"])[2][:10], "2026-12-09")
        self.assertEqual(json.loads(rows[3]["values_json"])[3], 0)

    def test_excel_errors_preserved_with_cell_type(self):
        workbook = Workbook()
        workbook.active.cell(1, 1, "#VALUE!")
        stream = io.BytesIO()
        workbook.save(stream)
        row = next(staging.source_rows(Path("data/raw/ofs/test.xlsx"), stream.getvalue(), "hash"))
        self.assertEqual(json.loads(row["values_json"]), ["#VALUE!"])
        self.assertEqual(json.loads(row["cell_types_json"]), ["e"])

    def test_csv_codes_empty_cells_and_signed_corrections(self):
        raw = 'Pays;GO Emission (kWh)\nNA;-12.345\nCH;\n'.encode('cp1252')
        rows = list(staging.source_rows(Path("data/raw/pronovo/test.csv"), raw, "hash"))
        self.assertEqual(json.loads(rows[1]["values_json"]), ["NA", "-12.345"])
        self.assertEqual(json.loads(rows[2]["values_json"]), ["CH", ""])
        with self.assertRaises(ValueError):
            list(staging.source_rows(Path("data/raw/pronovo/test.csv"), b'a;b\n1;2;3\n', "hash"))

    def test_interrupted_stream_does_not_publish_partial_file(self):
        with tempfile.TemporaryDirectory() as temp:
            with patch.object(staging, "source_rows", side_effect=ValueError("interrupted")):
                with self.assertRaises(ValueError):
                    staging.write_rows(Path("data/raw/pronovo/test.csv"), b"", "hash", Path(temp))
            self.assertEqual(list(Path(temp).rglob("*.parquet")), [])


class PronovoTests(unittest.TestCase):
    def test_signed_corrections_country_codes_and_no_transaction_deduplication(self):
        with duckdb.connect() as db:
            db.execute("CREATE TABLE pronovo_source_rows(raw_path VARCHAR, sha256 VARCHAR, source_row INTEGER, "
                       "available_at TIMESTAMPTZ, source_id VARCHAR, values_json VARCHAR, cell_types_json VARCHAR)")
            values = ["", "Wind", "NA", "", "", "-12.345", "0", "0", "0", "0", "0", "", "1.2025", "NA"]
            db.execute("INSERT INTO pronovo_source_rows VALUES (?, 'hash', 1, NULL, 'SRC-10', ?, '[]')",
                       ["data/raw/pronovo/guarantees_of_origin/2025 Q1.csv",  json.dumps(["Date: 08.07.2026"])])
            for number in (5, 6):
                db.execute("INSERT INTO pronovo_source_rows VALUES (?, 'hash', ?, NULL, 'SRC-10', ?, '[]')",
                           ["data/raw/pronovo/guarantees_of_origin/2025 Q1.csv", number, json.dumps(values)])
            register(db)
            result = db.execute("SELECT count(*), sum(emission_kwh), min(country_raw), "
                                "count(transaction_at_local_unqualified), count(available_at) "
                                "FROM pronovo_go_transactions").fetchone()
            self.assertEqual(result[0], 2)
            self.assertEqual(str(result[1]), "-24.690000000")
            self.assertEqual(result[2:], ("NA", 0, 0))


class WorldBankTests(unittest.TestCase):
    def test_error_cell_keeps_marker_and_missing_status(self):
        book = Workbook()
        book.remove(book.active)
        for name, count, first in [("Monthly Prices", 71, 7), ("Monthly Indices", 16, 10)]:
            sheet = book.create_sheet(name)
            sheet.cell(4, 1, "Updated on December 02, 2026")
            for col in range(2, count + 2):
                sheet.cell(5 if first == 7 else 9, col, f"Series {col}")
                if first == 7:
                    sheet.cell(6, col, "($/mmbtu)")
                sheet.cell(first, col, 1.23)
            sheet.cell(first, 1, "1960M01")
        book["Monthly Prices"].cell(7, 2, "#VALUE!")
        stream = io.BytesIO()
        book.save(stream)
        rows = build_world_bank.transform(stream.getvalue(), "hash", "local.xlsx").to_pylist()
        self.assertEqual(len(rows), 87)
        self.assertEqual(sum(r["source_error"] for r in rows), 1)
        self.assertTrue(rows[0]["missing_value"])
        self.assertEqual(rows[0]["value_raw"], "#VALUE!")
        self.assertIsNone(rows[0]["value"])


if __name__ == "__main__":
    unittest.main()
