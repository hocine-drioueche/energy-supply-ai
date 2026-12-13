"""Régressions sur les cotations et les versions de taux de change."""
import io
import unittest
from datetime import UTC, date, datetime
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb
import pyarrow as pa
import pyarrow.parquet as pq

from scripts.ingestion import build_fx as fx


class FxTests(unittest.TestCase):
    def test_numeric_contract(self):
        self.assertIsNone(fx.positive_rate(""))
        self.assertEqual(fx.positive_rate("0.90010"), Decimal("0.90010"))
        for raw in ("nan", "Inf", "-0.2", "0", "abc"):
            with self.assertRaises(ValueError):
                fx.positive_rate(raw)

    def test_wrong_denominator_and_multiplier(self):
        header = "KEY,FREQ,CURRENCY,CURRENCY_DENOM,EXR_TYPE,EXR_SUFFIX,UNIT,UNIT_MULT\n"
        for denom, exponent in (("USD", "0"), ("EUR", "2")):
            row = f"EXR.D.CHF.EUR.SP00.A,D,CHF,{denom},SP00,A,CHF,{exponent}\n"
            with self.assertRaisesRegex(ValueError, "cotation"):
                list(fx.ecb_rows(io.StringIO(header + row)))

    def test_versions_preserve_availability_and_cross_rate_direction(self):
        with TemporaryDirectory() as temp, duckdb.connect() as db:
            files = {"snb": [], "ecb": []}
            for source in files:
                for i, received in enumerate([None, datetime(2026, 12, 10, tzinfo=UTC),
                                              datetime(2026, 12, 11, tzinfo=UTC)]):
                    rows = []
                    for currency, rate in [("CHF", 0.9 + i * 0.1), ("USD", 1.25)]:
                        rows.append(dict(series_key=f"M0_{currency}1", quote_currency=currency,
                                         reference_date=date(2026, 11, 30), window_end=date(2026, 12, 10),
                                         rate=rate, obs_conf="", obs_status="A", sha256="test",
                                         snapshot_id="phase01" if i == 0 else str(i), available_at=received,
                                         aggregation="monthly_average", method_period="from_2018_04",
                                         unit="CHF per EUR", instrument="spot_reference"))
                    table = pa.Table.from_pylist(rows)
                    table = table.set_column(table.schema.get_field_index("available_at"), "available_at",
                                             pa.array([received]*2,type=pa.timestamp("us",tz="UTC")))
                    path = Path(temp)/f"{source}-{i}.parquet"
                    pq.write_table(table,path)
                    files[source].append(path)
            fx.register(db, files)
            query = "SELECT chf_per_usd FROM ecb_cross_select(?::TIMESTAMPTZ, false)"
            self.assertEqual(db.execute(query, ["2026-12-09 00:00:00Z"]).fetchall(), [])
            self.assertAlmostEqual(db.execute(query, ["2026-12-10 12:00:00Z"]).fetchone()[0], 1.0/1.25)
            self.assertAlmostEqual(db.execute("SELECT chf_per_usd FROM ecb_chf_per_usd").fetchone()[0], 1.1/1.25)
