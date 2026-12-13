"""Intègre les flux électriques journaliers de la zone de réglage suisse."""
from datetime import date
from pathlib import Path

from scripts.ingestion import ofen_border_flows as border

RAW_PATH = Path("data/raw/ofen/energy_dashboard/ogd107_strom_import_export.csv")
PRODUCT = border.BorderProduct("electricity", RAW_PATH, "https://energiedashboard.admin.ch/strom/import-export",
                               "Date", "Nettoimport", 2)


def build():
    return border.build(PRODUCT, date(2017, 1, 1), date(2026, 12, 5))
