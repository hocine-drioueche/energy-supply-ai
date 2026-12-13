"""Contrôle du rapprochement des mesures sur les journées civiles suisses."""
import unittest
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb
import pyarrow as pa
import pyarrow.parquet as pq

from scripts.ingestion.build_ofen_consumption import COLUMNS, SCHEMA, register


class ConsumptionTests(unittest.TestCase):
    def test_spring_day_and_incomplete_series(self):
        day = date(2026, 3, 29)
        rows = [dict(observation_date=day, source_column=column, consumption_gwh=100) for column in COLUMNS]
        with TemporaryDirectory() as folder, duckdb.connect() as db:
            path = Path(folder) / "consumption.parquet"
            pq.write_table(pa.Table.from_pylist(rows, schema=SCHEMA), path)
            db.execute("SET TimeZone='America/New_York'")
            db.execute("""
                CREATE TABLE swissgrid_quarter_hour AS
                SELECT t AS period_start, t + INTERVAL '15 minutes' AS period_end,
                       'grid' AS filename, 1000000.0 AS C1, 2000000.0 AS C3
                FROM generate_series(TIMESTAMPTZ '2026-03-28 23:00:00+00',
                                     TIMESTAMPTZ '2026-03-29 21:45:00+00', INTERVAL '15 minutes') AS g(t)
            """)
            db.execute("CREATE TABLE swissgrid_provenance AS SELECT 'grid' AS filename, 'source' AS raw_path, 'h' AS sha256")
            register(db, path)
            query = "SELECT slots, swissgrid_column, difference_gwh FROM ofen_consumption_swissgrid_comparison ORDER BY 2"
            self.assertEqual(db.execute(query).fetchall(), [(92, "C1", 8), (92, "C3", -84)])
            db.execute("UPDATE swissgrid_quarter_hour SET C1=NULL WHERE period_start=(SELECT min(period_start) FROM swissgrid_quarter_hour)")
            self.assertEqual(db.execute(query).fetchall(), [(92, "C3", -84)])
            # Même nombre de lignes, mais le dernier créneau remplace le premier.
            db.execute("DELETE FROM swissgrid_quarter_hour WHERE C1 IS NULL")
            db.execute("INSERT INTO swissgrid_quarter_hour SELECT * FROM swissgrid_quarter_hour ORDER BY period_start DESC LIMIT 1")
            self.assertEqual(db.execute(query).fetchall(), [])
