"""Construit le lot local Swissgrid à partir des millésimes audités en phase 01."""
import csv
import hashlib
import json
import math
import os
import re
import tempfile
from datetime import UTC, date, datetime, time, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import duckdb
import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
from python_calamine import CalamineWorkbook

ROOT = Path(__file__).resolve().parents[2]
AUDIT = ROOT / "reports/audit/swissgrid"
RAW_MANIFEST = ROOT / "reports/audit/phase01/raw_manifest.csv"
OUTPUT = ROOT / "data/processed/swissgrid"
SHEET = "Zeitreihen0h15"
ZONE = ZoneInfo("Europe/Zurich")
STEP = timedelta(minutes=15)


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def source_clock(value):
    if isinstance(value, datetime):
        return value
    if isinstance(value, date):
        return datetime.combine(value, time.min)
    return datetime.strptime(value, "%d.%m.%Y %H:%M")


def clock_rule(start, year, raw_clock):
    stamp = start + STEP if year < 2025 else start
    local = stamp.astimezone(ZONE)
    expected = local.replace(tzinfo=None)
    if raw_clock == expected:
        return False
    if (year <= 2020 and local.fold and local.time() == time(2)
            and raw_clock == expected + timedelta(hours=1)):
        return True
    raise ValueError(f"{year} : heure locale inattendue {raw_clock}, attendu {expected}")


def convert_year(source, destination, annual, schema, quality):
    year = int(annual["year"])
    count = int(annual["rows"])
    start = datetime(year, 1, 1, tzinfo=ZONE).astimezone(UTC)
    clocks, legacy_rows = [], []
    values = np.empty((count, len(schema) - 1), dtype=np.float64)
    with CalamineWorkbook.from_path(source) as workbook:
        rows = workbook.get_sheet_by_name(SHEET).iter_rows()
        labels, units = next(rows), next(rows)
        if labels != [entry["label"] for entry in schema] or units != [entry["unit"] for entry in schema]:
            raise ValueError(f"{year} : changement de libellé ou d’unité")
        for i, row in zip(range(count), rows, strict=True):
            raw_clock = source_clock(row[0])
            if clock_rule(start + i * STEP, year, raw_clock):
                legacy_rows.append(i + 3)
            clocks.append(raw_clock)
            values[i] = row[1:]
    if len(legacy_rows) != int(annual["legacy_explained"]) or not np.isfinite(values).all():
        raise ValueError(f"{year} : écart avec les contrôles de temps ou de valeurs")
    utc = [start + i * STEP for i in range(count)]
    if (utc[0] != datetime.fromisoformat(annual["first_utc_candidate"])
            or utc[-1] != datetime.fromisoformat(annual["last_utc_candidate"])):
        raise ValueError(f"{year} : couverture différente de l’audit")
    table = {
        "period_start": pa.array(utc, type=pa.timestamp("us", tz="UTC")),
        "period_end": pa.array([t + STEP for t in utc], type=pa.timestamp("us", tz="UTC")),
        "source_local_time": pa.array(clocks, type=pa.timestamp("us")),
        "excel_row": pa.array(range(3, count + 3), type=pa.int32()),
    }
    for i, entry in enumerate(schema[1:]):
        table[entry["column"]] = values[:, i]
    pq.write_table(pa.table(table), destination, compression="zstd")
    restored = pq.read_table(destination)
    for i, entry in enumerate(schema[1:]):
        column = entry["column"]
        observed = restored[column].to_numpy()
        if not np.array_equal(observed, values[:, i]):
            raise ValueError(f"{year}/{column} : altération dans le Parquet")
        reference = quality[year, column]
        metrics = {"min": observed.min(), "max": observed.max(), "sum": observed.sum(),
                   "zeros": np.count_nonzero(observed == 0), "negatives": np.count_nonzero(observed < 0)}
        for name, result in metrics.items():
            if not math.isclose(result, float(reference[name]), rel_tol=1e-10, abs_tol=1e-6):
                raise ValueError(f"{year}/{column} : divergence de {name}")
    return {"year": year, "rows": count, "legacy_excel_rows": legacy_rows,
            "first_start_utc": utc[0].isoformat(), "last_end_utc": (utc[-1] + STEP).isoformat()}


def build():
    annual = read_csv(AUDIT / "annual_summary.csv")
    schema = read_csv(AUDIT / "schema_inventory.csv")
    quality = {(int(r["year"]), r["column"]): r for r in read_csv(AUDIT / "variable_quality.csv")}
    inputs = {r["path"]: r["sha256"] for r in read_csv(RAW_MANIFEST)
              if r["path"].startswith("data/raw/swissgrid/")}
    for path, digest in inputs.items():
        if sha256(ROOT / path) != digest:
            raise ValueError(f"Empreinte source différente du manifeste : {path}")
    references = {p.name: sha256(p) for p in (AUDIT / "annual_summary.csv", AUDIT / "schema_inventory.csv",
                                               AUDIT / "variable_quality.csv")}
    identity = {"source_id": "SRC-03", "inputs": inputs, "sheet": SHEET, "audit": references,
                "transform_sha256": sha256(Path(__file__))}
    version = hashlib.sha256(json.dumps(identity, sort_keys=True).encode()).hexdigest()
    final = OUTPUT / version
    OUTPUT.mkdir(parents=True, exist_ok=True)
    if final.exists():
        manifest = json.loads((final / "manifest.json").read_text())
        if manifest["identity"] != identity or set(manifest["outputs"]) != {
                f"{r['year']}.parquet" for r in annual}:
            raise ValueError("Manifeste du lot incohérent")
        for name, digest in manifest["outputs"].items():
            if sha256(final / name) != digest:
                raise ValueError(f"Sortie altérée : {name}")
        return final

    # Les lecteurs consomment seulement les répertoires publiés par renommage.
    with tempfile.TemporaryDirectory(dir=OUTPUT, prefix=".staging-") as temp:
        stage = Path(temp) / "batch"
        stage.mkdir()
        years = []
        canonical = {int(m[1]): path for path in inputs
                     if (m := re.search(r"/EnergieUebersichtCH-(\d{4})\.xlsx?$", path))}
        for item in annual:
            year = int(item["year"])
            path = canonical[year]
            result = convert_year(ROOT / path, stage / f"{year}.parquet", item,
                                  [s for s in schema if s["year"] == str(year)], quality)
            years.append({**result, "raw_path": path})
        with duckdb.connect() as db:
            stats = db.execute("""
                SELECT count(*), count(DISTINCT period_start),
                       count(*) FILTER (WHERE prev_end <> period_start OR
                                              period_end - period_start <> INTERVAL '15 minutes')
                FROM (SELECT *, lag(period_end) OVER (ORDER BY period_start) AS prev_end
                      FROM read_parquet(?))
            """, [str(stage / "*.parquet")]).fetchone()
        if stats != (sum(r["rows"] for r in years), stats[0], 0):
            raise ValueError(f"Grille interannuelle invalide : {stats}")
        manifest = {"identity": identity, "years": years, "rows": stats[0],
                    "distinct_starts": stats[1], "time_errors": stats[2],
                    "available_at": None, "license": "redistribution_unconfirmed",
                    "data_type": "observation", "outputs": {p.name: sha256(p) for p in stage.glob("*.parquet")}}
        (stage / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
        try:
            os.rename(stage, final)
        except OSError:
            if not final.exists() or (final / "manifest.json").read_bytes() != (stage / "manifest.json").read_bytes():
                raise
    return final


if __name__ == "__main__":
    print(build())
