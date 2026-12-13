"""Conserve séparément estimations nationales et prévisions finales OFEN locales."""
import io
from pathlib import Path

import pandas as pd
import pyarrow as pa

from scripts.ingestion.weather_storage import publish, read_audited_raw

PRODUCTS = {
    "ofen_national_consumption_estimated": (
        "ogd103_stromverbrauch_geschaetzt_swissgrid.csv",
        ["Landesverbrauch_geschaetzt_SG_GWh"], "estimate", "national",
    ),
    "ofen_final_consumption_forecast": (
        "ogd110_strom_verbrauch_prognose.csv",
        [f"Endverbrauch_Prognose_{level}_GWh" for level in ("Min", "Mittel", "Max")],
        "forecast", "final",
    ),
}
SCHEMA = pa.schema([
    ("target_date", pa.date32()), ("source_column", pa.string()),
    ("value_raw", pa.string()), ("consumption_gwh", pa.int32()),
    ("geography", pa.string()), ("consumption_scope", pa.string()),
    ("data_type", pa.string()), ("source_id", pa.string()),
    ("raw_path", pa.string()), ("source_row", pa.int32()), ("sha256", pa.string()),
    ("available_at", pa.timestamp("us", tz="UTC")),
    ("issued_at", pa.timestamp("us", tz="UTC")),
], metadata={"unit": "GWh", "publisher": "OFEN",
             "availability": "Unknown; retrospective local use only",
             "bounds": "Published Min/Max; confidence level unknown"})


def transform(raw, checksum, path, columns, data_type, scope):
    frame = pd.read_csv(io.BytesIO(raw), encoding="utf-8-sig", dtype=str, keep_default_na=False)
    if list(frame.columns) != ["Datum", *columns] or frame.empty:
        raise ValueError("Schéma de demande OFEN inattendu ou vide")
    dates = pd.to_datetime(frame.Datum, format="%Y-%m-%d", errors="raise")
    if not dates.dt.strftime("%Y-%m-%d").equals(frame.Datum):
        raise ValueError("Dates non canoniques")
    if not dates.equals(pd.Series(pd.date_range(dates.iloc[0], dates.iloc[-1], freq="D"))):
        raise ValueError("Calendrier discontinu, désordonné ou dupliqué")
    for column in columns:
        if not frame[column].str.fullmatch(r"[0-9]+").all():
            raise ValueError(f"Valeur absente ou invalide : {column}")
    values = frame[columns].astype("int64")
    if (values > 2147483647).any().any():
        raise ValueError("Valeur hors capacité int32")
    if len(columns) == 3 and not (
        (values.iloc[:, 0] <= values.iloc[:, 1]) & (values.iloc[:, 1] <= values.iloc[:, 2])
    ).all():
        raise ValueError("Bornes prévisionnelles inversées")
    rows = [dict(target_date=dates.iloc[index].date(), source_column=column,
                 value_raw=frame.iloc[index][column], consumption_gwh=int(values.iloc[index][column]),
                 geography="CH", consumption_scope=scope, data_type=data_type, source_id="SRC-06",
                 raw_path=str(path), source_row=index + 2, sha256=checksum,
                 available_at=None, issued_at=None)
            for index in range(len(frame)) for column in columns]
    return pa.Table.from_pylist(rows, schema=SCHEMA)


def build():
    paths = {}
    for product, (filename, columns, data_type, scope) in PRODUCTS.items():
        path = Path("data/raw/ofen/energy_dashboard") / filename
        raw, checksum = read_audited_raw(path)
        table = transform(raw, checksum, path, columns, data_type, scope)
        paths[product] = publish(table, product, family="ofen")
    return paths
