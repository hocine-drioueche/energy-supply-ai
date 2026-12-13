"""Production publiée : valeurs et calendrier conservés sans présumer du réalisé."""
import io
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow as pa

from scripts.ingestion.weather_storage import publish, read_audited_raw

RAW_PATH = Path("data/raw/ofen/energy_dashboard/ogd104_stromproduktion_swissgrid.csv")
# Repère du contrôle initial, jamais remplacé par la date de relance.
REFERENCE_DATE = date(2026, 12, 9)
CATEGORIES = {"Flusskraft", "Kernkraft", "Photovoltaik", "Speicherkraft", "Thermische", "Wind"}
SCHEMA = pa.schema([
    ("target_date", pa.date32()), ("energy_source_raw", pa.string()),
    ("production_gwh", pa.float64()), ("value_raw", pa.string()),
    ("missing_value", pa.bool_()), ("after_audit_reference", pa.bool_()),
    ("audit_reference_date", pa.date32()), ("data_type", pa.string()),
    ("geography", pa.string()), ("unit", pa.string()), ("source_id", pa.string()),
    ("raw_path", pa.string()), ("source_row", pa.int32()), ("sha256", pa.string()),
    ("available_at", pa.timestamp("us", tz="UTC")),
], metadata={"availability": "Unknown", "status": "Published; observed/estimated status unqualified"})


def transform(raw, checksum, path=RAW_PATH):
    frame = pd.read_csv(io.BytesIO(raw), encoding="utf-8-sig", dtype=str, keep_default_na=False)
    if list(frame.columns) != ["Datum", "Energietraeger", "Produktion_GWh"] or frame.empty:
        raise ValueError("Schéma de production inattendu")
    dates = pd.to_datetime(frame.Datum, format="%Y-%m-%d", errors="raise")
    if not dates.dt.strftime("%Y-%m-%d").equals(frame.Datum):
        raise ValueError("Dates non canoniques")
    if set(frame.Energietraeger) != CATEGORIES or frame.duplicated(["Datum", "Energietraeger"]).any():
        raise ValueError("Catégorie inattendue ou clé dupliquée")
    expected = pd.date_range(dates.min(), dates.max()).strftime("%Y-%m-%d").tolist()
    for _, group in frame.groupby("Energietraeger"):
        if sorted(group.Datum) != expected:
            raise ValueError("Calendrier incomplet par filière")
    missing = frame.Produktion_GWh.eq("")
    values = pd.to_numeric(frame.Produktion_GWh.mask(missing), errors="raise")
    if not np.isfinite(values[~missing]).all():
        raise ValueError("Valeur non finie")
    return pa.Table.from_pylist([
        dict(target_date=dates.iloc[i].date(), energy_source_raw=row.Energietraeger,
             production_gwh=None if missing.iloc[i] else float(values.iloc[i]),
             value_raw=row.Produktion_GWh, missing_value=bool(missing.iloc[i]),
             after_audit_reference=dates.iloc[i].date() > REFERENCE_DATE,
             audit_reference_date=REFERENCE_DATE, data_type="published_unqualified",
             geography="CH", unit="GWh", source_id="SRC-06", raw_path=str(path),
             source_row=i + 2, sha256=checksum, available_at=None)
        for i, row in enumerate(frame.itertuples(index=False))
    ], schema=SCHEMA)


def build():
    raw, checksum = read_audited_raw(RAW_PATH)
    return {"ofen_electricity_production_published": publish(
        transform(raw, checksum), "ofen_electricity_production_published", family="ofen")}
