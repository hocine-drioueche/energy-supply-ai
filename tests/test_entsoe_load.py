"""Contrôles des courbes de charge, versions et disponibilités ENTSO-E."""
import hashlib
import unittest
from datetime import date, datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import duckdb
import pyarrow.parquet as pq
import requests

from scripts.ingestion import build_entsoe_load as load
from scripts.ingestion import capture_entsoe_load as fetch
from scripts.ingestion.backfill_entsoe_load import windows


def sample(positions, curve="A03", received="2026-10-25T00:00Z", zone=load.CH):
    points = "".join(f"<Point><position>{n}</position><quantity>{v}</quantity></Point>"
                     for n, v in positions)
    body = f"""<GL_MarketDocument xmlns="urn:example"><type>A65</type>
        <process.processType>A01</process.processType><mRID>doc</mRID>
        <revisionNumber>1</revisionNumber><createdDateTime>2026-10-24T11:00Z</createdDateTime>
        <TimeSeries><mRID>1</mRID><businessType>A04</businessType><objectAggregation>A01</objectAggregation>
        <outBiddingZone_Domain.mRID>{zone}</outBiddingZone_Domain.mRID>
        <quantity_Measure_Unit.name>MAW</quantity_Measure_Unit.name><curveType>{curve}</curveType>
        <Period><timeInterval><start>2026-10-25T01:00Z</start><end>2026-10-25T02:00Z</end>
        </timeInterval><resolution>PT15M</resolution>{points}</Period></TimeSeries></GL_MarketDocument>""".encode()
    receipt = {"product": "day_ahead", "params": {"processType": "A01", "documentType": "A65",
               "outBiddingZone_Domain": load.CH, "periodStart": "202610250100", "periodEnd": "202610250200"},
               "retrieved_at": received, "sha256": hashlib.sha256(body).hexdigest()}
    return load.decode(body, receipt, received)


class LoadTests(unittest.TestCase):
    def test_curves_and_leading_gap(self):
        points = [(2, "50.0"), (4, "80")]
        table = sample(points)
        self.assertEqual(table["xml_position"].to_pylist(), [2, 2, 4])
        self.assertEqual(table["quantity_raw"].to_pylist(), ["50.0", "50.0", "80"])
        self.assertEqual(sample(points, "A01")["slot_position"].to_pylist(), [2, 4])

    def test_invalid_point_and_zone(self):
        for points in ([(0, "50")], [(5, "60")], [(1, "NaN")], [(1, "1"), (1, "2")]):
            with self.assertRaises(ValueError):
                sample(points)
        with self.assertRaises(ValueError):
            sample([(1, "50")], zone="invalid")

    def test_newer_snapshot_replaces_whole_window_at_reception(self):
        with TemporaryDirectory() as temp, duckdb.connect() as db:
            paths = [Path(temp) / f"{n}.parquet" for n in range(2)]
            first = sample([(1, "50")])
            later = sample([(3, "70")], received="2026-10-25T00:30Z")
            for path, table in zip(paths, [first, later], strict=True):
                pq.write_table(table, path)
            load.register(db, paths)
            for cutoff, slots in [("2026-10-24T23:59Z", []), ("2026-10-25T00:05Z", [1, 2, 3, 4]),
                                  ("2026-10-25T00:30Z", [3, 4]), ("2026-10-25T01:40Z", [4])]:
                result = db.execute("SELECT slot_position FROM entsoe_day_ahead_as_of(?) ORDER BY 1",
                                    [datetime.fromisoformat(cutoff)]).fetchall()
                self.assertEqual([r[0] for r in result], slots)

    def test_network_failure_does_not_expose_request_or_publish(self):
        with TemporaryDirectory() as temp, patch.object(fetch, "STORE", Path(temp)), patch.object(
                fetch, "token", return_value="example-test-value"), patch.object(
                fetch.requests, "get", side_effect=requests.Timeout("example-test-value")):
            with self.assertRaises(RuntimeError) as error:
                fetch.capture("actual", date(2026, 1, 1), date(2026, 1, 2))
            self.assertNotIn("example-test-value", str(error.exception))
            self.assertEqual(list(Path(temp).iterdir()), [])

    def test_backfill_leap_windows_contiguous(self):
        spans = list(windows(date(2015, 1, 1), date(2017, 1, 1)))
        self.assertEqual(len(spans), 3)
        self.assertEqual(sum((b - a).days for a, b in spans), 731)
        self.assertEqual(spans[0][1], spans[1][0])
        self.assertEqual(spans[1][1], spans[2][0])
