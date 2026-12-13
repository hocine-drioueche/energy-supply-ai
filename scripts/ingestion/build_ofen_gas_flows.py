"""Intègre les flux gaziers aux frontières suisses et rapproche le solde publié."""
from datetime import date
from pathlib import Path

from scripts.ingestion import ofen_border_flows as border

RAW_PATH = Path("data/raw/ofen/energy_dashboard/ogd101_gas_import_export.csv")
PRODUCT = border.BorderProduct("gas", RAW_PATH, "https://energiedashboard.admin.ch/gas/import",
                               "Datum", "Nettoimport_CH_GWh", 1)
HEADERS = [PRODUCT.date_column, *border.FLOW_COLUMNS, PRODUCT.net_column]
FIRST, LAST = date(2022, 12, 1), date(2026, 12, 4)
MISSING_DAY = date(2026, 11, 22)


def read_flows(raw, checksum, first, last, expected_gaps):
    return border.read_flows(PRODUCT, raw, checksum, first, last, expected_gaps)


def build():
    return border.build(PRODUCT, FIRST, LAST, {MISSING_DAY})
