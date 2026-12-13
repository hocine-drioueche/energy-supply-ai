"""Contrôles des prévisions archivées et de leur disponibilité historique."""
import hashlib
import json
import unittest
from datetime import UTC, datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import duckdb
import pyarrow as pa
import pyarrow.parquet as pq

from scripts.ingestion import open_meteo
from scripts.ingestion.build_catalog import forecast_views


class ForecastTests(unittest.TestCase):
    def setUp(self):
        self.start = datetime(2026, 12, 10, tzinfo=UTC)
        self.times = [(self.start + timedelta(hours=i)).strftime("%Y-%m-%dT%H:%M")
                      for i in range(72)]
        self.payload = {
            "utc_offset_seconds": 0, "latitude": 47.0, "longitude": 6.95, "elevation": 485,
            "hourly_units": {"time": "iso8601", **open_meteo.UNITS},
            "hourly": {"time": self.times, **{key: [1.0] * 72 for key in open_meteo.UNITS}},
        }
        self.params = open_meteo.station_params()["NEU"]

    def decode(self, acquired):
        raw = json.dumps(self.payload).encode()
        receipt = {"retrieved_at": acquired.isoformat(), "params": self.params,
                   "sha256": hashlib.sha256(raw).hexdigest()}
        return open_meteo.decode("NEU", receipt, raw)

    def test_as_of_uses_only_latest_available_forecast(self):
        with TemporaryDirectory() as temp, duckdb.connect() as db:
            paths = []
            for hour in (5, 9):
                self.payload["hourly"]["temperature_2m"] = [float(hour)] * 72
                table = self.decode(self.start + timedelta(hours=hour))
                table = table.append_column("capture_id", pa.array([str(hour)] * len(table)))
                path = Path(temp) / f"{hour}.parquet"
                pq.write_table(table, path)
                paths.append(path)
            forecast_views(db, paths)
            for hour, version in ((4, None), (6, 5), (9, 9)):
                decision = self.start + timedelta(hours=hour)
                records = db.execute("SELECT DISTINCT temperature_2m FROM forecast_as_of(?)",
                                     [decision]).fetchall()
                self.assertEqual(records, [] if version is None else [(float(version),)])
                invalid = db.execute("SELECT count(*) FROM forecast_as_of(?) WHERE valid_at <= ?",
                                     [decision, decision]).fetchone()[0]
                self.assertEqual(invalid, 0)

    def test_rejects_repeated_hour_and_changed_unit(self):
        self.payload["hourly"]["time"][1] = self.times[0]
        with self.assertRaisesRegex(ValueError, "grille"):
            self.decode(self.start)
        self.payload["hourly_units"]["wind_speed_10m"] = "km/h"
        with self.assertRaisesRegex(ValueError, "unités"):
            self.decode(self.start)

    def test_rejects_corrupted_payload_and_retains_missing_values(self):
        with self.assertRaisesRegex(ValueError, "altérée"):
            open_meteo.decode("NEU", {"sha256": "0" * 64}, b"invalid")
        self.payload["hourly"]["temperature_2m"][0] = None
        table = self.decode(self.start)
        self.assertEqual(table["temperature_2m"].null_count, 1)
        self.assertEqual(table["run_at"].null_count, 72)
        self.assertFalse(table["future_at_capture"][0].as_py())

    def test_failed_third_station_never_publishes_partial_batch(self):
        from requests import Timeout

        with TemporaryDirectory() as temp, patch.object(open_meteo, "STORE", Path(temp)), patch(
                "scripts.ingestion.open_meteo.requests.Session") as session:
            response = session.return_value.__enter__.return_value
            good = response.get.return_value
            good.content = json.dumps(self.payload).encode()
            response.get.side_effect = [good, good, Timeout()]
            with self.assertRaises(Timeout):
                open_meteo.capture()
            self.assertEqual(list(Path(temp).iterdir()), [])
