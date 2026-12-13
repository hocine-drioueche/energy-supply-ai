"""Régressions sur le calendrier et la publication locale des lots."""
import io
import json
import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from zipfile import BadZipFile, ZipFile

from scripts.ingestion import build_swissgrid
from scripts.ingestion.build_swissgrid import clock_rule
from scripts.ingestion.snapshot_ofs_dam import archive


def workbook(payload):
    output = io.BytesIO()
    with ZipFile(output, "w") as package:
        package.writestr("xl/workbook.xml", payload)
    return output.getvalue()


class IngestionTests(unittest.TestCase):
    def test_autumn_legacy_transition(self):
        start = datetime(2015, 10, 25, 0, 45, tzinfo=UTC)
        self.assertTrue(clock_rule(start, 2015, datetime(2015, 10, 25, 3)))
        with self.assertRaises(ValueError):
            clock_rule(start, 2015, datetime(2015, 10, 25, 4))

    def test_spring_end_and_autumn_start(self):
        self.assertFalse(clock_rule(datetime(2024, 3, 31, 0, 45, tzinfo=UTC),
                                    2024, datetime(2024, 3, 31, 3)))
        for hour in (0, 1):
            self.assertFalse(clock_rule(datetime(2025, 10, 26, hour, tzinfo=UTC),
                                        2025, datetime(2025, 10, 26, 2)))

    def test_interrupted_grid_batch_stays_unpublished(self):
        def interrupt(source, destination, annual, schema, quality):
            destination.write_bytes(b"partial")
            raise InterruptedError

        with TemporaryDirectory() as temp:
            folder = Path(temp)
            with patch.object(build_swissgrid, "OUTPUT", folder), patch.object(
                    build_swissgrid, "convert_year", interrupt), self.assertRaises(InterruptedError):
                build_swissgrid.build()
            self.assertEqual(list(folder.iterdir()), [])

    def test_archive_replay_revision_and_corruption(self):
        with TemporaryDirectory() as temp:
            folder = Path(temp)
            metadata = {"ids": {"damId": 1}}
            args = (folder, "su-f-05.02.91", metadata)
            first_payload = workbook("v1")
            with ThreadPoolExecutor(2) as pool:
                versions = list(pool.map(lambda _: archive(*args, first_payload), range(2)))
            self.assertEqual(versions[0], versions[1])
            first = versions[0]
            before = (first / "receipt.json").read_bytes()
            self.assertEqual(archive(*args, first_payload), first)
            self.assertEqual((first / "receipt.json").read_bytes(), before)
            revised = archive(*args, workbook("v2"))
            self.assertNotEqual(first, revised)
            self.assertEqual((first / "master.xlsx").read_bytes(), first_payload)
            with self.assertRaises(BadZipFile):
                archive(*args, b"partial")
            self.assertEqual(len(list(folder.rglob("receipt.json"))), 2)
            (first / "master.xlsx").write_bytes(b"damaged")
            with self.assertRaises(ValueError):
                archive(*args, first_payload)
            self.assertEqual(json.loads(before)["asset_id"], "1")
