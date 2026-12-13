"""Réconcilie les observations horaires SMN et quotidiennes NBCN avec l'audit."""
import json

import numpy as np
import pandas as pd
import pyarrow as pa

from scripts.ingestion.download_meteosuisse import PARAMS
from scripts.ingestion.weather_storage import ROOT, digest, publish

AUDIT = ROOT / "reports/audit/meteosuisse"
RAW = ROOT / "data/raw/meteosuisse/historical"


def audited_table(frame, path, checksum, units):
    if digest(path) != checksum:
        raise ValueError(f"{path.name} : empreinte modifiée")
    table = pa.Table.from_pandas(frame, preserve_index=False)
    table = table.append_column("available_at", pa.nulls(len(frame), type=pa.timestamp("us", tz="UTC")))
    return table.replace_schema_metadata({
        "source_id": "SRC-08", "producer": "MétéoSuisse", "data_type": "observation",
        "raw_path": str(path.relative_to(ROOT)), "sha256": checksum,
        "units": json.dumps(units, ensure_ascii=False), "license": "CC BY 4.0",
    })


def hourly_table(path, checksum):
    frame = pd.read_csv(path)
    variables = list(PARAMS.values())
    if list(frame.columns) != ["station", "timestamp", *variables]:
        raise ValueError("Changement de schéma horaire MétéoSuisse")
    frame["timestamp"] = pd.to_datetime(frame["timestamp"], utc=True, format="ISO8601")
    if frame.duplicated(["station", "timestamp"]).any() or np.isinf(frame[variables]).any().any():
        raise ValueError("Doublon ou valeur infinie dans les observations horaires")
    coverage = pd.read_csv(AUDIT / "station_coverage.csv").set_index("station")
    quality = pd.read_csv(AUDIT / "variable_quality.csv").set_index(["station", "variable"])
    gaps = pd.read_csv(AUDIT / "missing_hours.csv", parse_dates=["timestamp_utc"])
    if set(frame["station"]) != set(coverage.index):
        raise ValueError("Stations différentes de l’audit")
    for station, group in frame.groupby("station"):
        ref = coverage.loc[station]
        grid = pd.date_range(ref.start, ref.end, freq="h")
        times = pd.DatetimeIndex(group["timestamp"])
        expected_gaps = pd.DatetimeIndex(gaps.loc[gaps.station == station, "timestamp_utc"])
        if (len(times) != ref.rows or not times.isin(grid).all()
                or list(grid.difference(times)) != sorted(expected_gaps)):
            raise ValueError(f"{station} : grille UTC différente de l’audit")
        for variable in variables:
            values = group[variable]
            stats = quality.loc[station, variable]
            if ((int(values.isna().sum()), values.min(), values.max()) !=
                    (int(stats["missing"]), stats["min"], stats["max"])):
                raise ValueError(f"{station}/{variable} : divergence par rapport à l’audit")
    flags = pd.read_csv(AUDIT / "flag_dewpoint_above_temperature.csv", parse_dates=["timestamp"])
    keys = ["station", "timestamp"]
    frame["audit_dewpoint_flag"] = pd.MultiIndex.from_frame(frame[keys]).isin(pd.MultiIndex.from_frame(flags[keys]))
    if frame["audit_dewpoint_flag"].sum() != len(flags):
        raise ValueError("Anomalies historiques non réconciliées")
    params = pd.read_csv(AUDIT / "selected_parameters.csv").set_index("parameter_shortname")
    units = {name: params.at[code, "parameter_unit"] for code, name in PARAMS.items()}
    return audited_table(frame, path, checksum, units)


def daily_table(path, checksum):
    frame = pd.read_csv(path, sep=";")
    frame["date"] = pd.to_datetime(frame["reference_timestamp"], format="%d.%m.%Y %H:%M")
    grid = pd.date_range("1901-01-01", "2025-12-31", freq="D")
    if set(frame.station_abbr) != {"CDF"} or not pd.DatetimeIndex(frame.date).equals(grid):
        raise ValueError("Grille quotidienne NBCN différente de l’audit")
    ref = pd.read_csv(AUDIT / "daily_quality.csv", index_col=0)
    if frame.isna().sum().to_dict() != ref["missing"].to_dict():
        raise ValueError("Cellules absentes NBCN différentes de l’audit")
    variables = frame.columns.difference(["station_abbr", "reference_timestamp", "date"])
    if np.isinf(frame[variables]).any().any():
        raise ValueError("Valeur NBCN infinie")
    frame["date"] = frame["date"].dt.date
    return audited_table(frame, path, checksum, {name: None for name in variables})


def build():
    manifest = pd.read_csv(ROOT / "reports/audit/phase01/raw_manifest.csv").set_index("path")
    outputs = {}
    for product, name, reader in (
        ("meteosuisse_hourly", "meteosuisse_horaire_2015_present_utc.csv", hourly_table),
        ("meteosuisse_nbcn_daily", "ogd-nbcn_cdf_d_historical.csv", daily_table),
    ):
        path = RAW / name
        checksum = manifest.at[str(path.relative_to(ROOT)), "sha256"]
        outputs[product] = publish(reader(path, checksum), product)
    return outputs


if __name__ == "__main__":
    print(build())
