"""Capture et rejoue des prévisions horaires pour les trois sites neuchâtelois."""
import csv
import hashlib
import json
import math
from datetime import UTC, datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory

import pyarrow as pa
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from scripts.ingestion.weather_storage import ROOT, publish

API = "https://api.open-meteo.com/v1/forecast"
STORE = ROOT / "data/raw/open_meteo/forecasts"
MODEL = "icon_eu"
DAYS = 3
UNITS = {"temperature_2m": "°C", "relative_humidity_2m": "%", "dew_point_2m": "°C",
         "shortwave_radiation": "W/m²", "wind_speed_10m": "m/s", "wind_direction_10m": "°",
         "wind_gusts_10m": "m/s", "precipitation": "mm", "sunshine_duration": "s",
         "surface_pressure": "hPa", "cloud_cover": "%", "apparent_temperature": "°C"}


def station_params(*, model=MODEL, days=DAYS):
    if (model, days) not in ((MODEL, DAYS), ('gfs_global', 10)):
        raise ValueError('Contrat de prévision inconnu')
    with (ROOT / "reports/audit/meteosuisse/selected_stations.csv").open(newline="") as stream:
        return {r["station_abbr"]: {"latitude": r["station_coordinates_wgs84_lat"],
                                    "longitude": r["station_coordinates_wgs84_lon"],
                                    "elevation": r["station_height_masl"], "models": model,
                                    "hourly": ",".join(UNITS), "wind_speed_unit": "ms",
                                    "forecast_days": days, "timezone": "GMT"}
                for r in csv.DictReader(stream)}


def decode(station, receipt, raw):
    if hashlib.sha256(raw).hexdigest() != receipt["sha256"]:
        raise ValueError(f"{station} : réponse altérée")
    data = json.loads(raw)
    if data["utc_offset_seconds"] != 0 or data["hourly_units"] != {"time": "iso8601", **UNITS}:
        raise ValueError(f"{station} : unités ou fuseau inattendus")
    acquired = datetime.fromisoformat(receipt["retrieved_at"])
    if acquired.utcoffset() != timedelta(0):
        raise ValueError("Date de récupération UTC requise")
    hourly = data["hourly"]
    times = [datetime.strptime(s, "%Y-%m-%dT%H:%M").replace(tzinfo=UTC) for s in hourly["time"]]
    days = receipt['params']['forecast_days']
    expected = station_params(model=receipt['params']['models'], days=days)
    if station not in expected or receipt['params'] != expected[station]:
        raise ValueError('Contrat de requête inconnu')
    if (len(times) != days * 24 or times[0].hour or times[0].minute or
            any(b - a != timedelta(hours=1) for a, b in zip(times, times[1:]))):
        raise ValueError(f"{station} : grille horaire incomplète")
    params = receipt["params"]
    columns = {}
    for key in UNITS:
        values = hourly[key]
        if len(values) != len(times) or any(
                v is not None and (type(v) not in (int, float) or not math.isfinite(v)) for v in values):
            raise ValueError(f"{station}/{key} : valeurs invalides")
        columns[key] = pa.array(values, type=pa.float64())
    size = len(times)
    fields = {"station": station, "model_name": params["models"], "source_id": "SRC-09",
              "data_type": "forecast", "available_at": acquired, "sha256": receipt["sha256"],
              "requested_latitude": float(params["latitude"]), "requested_longitude": float(params["longitude"]),
              "requested_elevation_m": float(params["elevation"]), "grid_latitude": data["latitude"],
              "grid_longitude": data["longitude"], "response_elevation_m": data["elevation"]}
    columns.update({k: [v] * size for k, v in fields.items()})
    columns["valid_at"] = times
    columns["run_at"] = pa.nulls(size, type=pa.timestamp("us", tz="UTC"))
    columns["lead_time_hours"] = pa.nulls(size, type=pa.float64())
    columns["future_at_capture"] = [t > acquired for t in times]
    return pa.table(columns).replace_schema_metadata({"producer": "Open-Meteo / " + params['models'], "license": "CC BY 4.0",
                                                      "units": json.dumps(UNITS, ensure_ascii=False)})


def capture(*, model=MODEL, days=DAYS):
    STORE.mkdir(parents=True, exist_ok=True)
    with requests.Session() as session, TemporaryDirectory(dir=STORE, prefix=".capture-") as temp:
        session.mount("https://", HTTPAdapter(max_retries=Retry(total=2, backoff_factor=1,
                      status_forcelist=(429, 502, 503, 504), allowed_methods={"GET"})))
        stage = Path(temp) / "batch"
        stage.mkdir()
        receipts = {}
        for station, params in station_params(model=model, days=days).items():
            response = session.get(API, params=params, timeout=(10, 30))
            response.raise_for_status()
            raw = response.content
            receipt = {"retrieved_at": datetime.now(UTC).isoformat(), "params": params,
                       "sha256": hashlib.sha256(raw).hexdigest(), "url": API}
            decode(station, receipt, raw)
            (stage / f"{station}.json").write_bytes(raw)
            receipts[station] = receipt
        manifest = json.dumps(receipts, indent=2, sort_keys=True).encode()
        (stage / "receipt.json").write_bytes(manifest)
        version = STORE / hashlib.sha256(manifest).hexdigest()
        stage.rename(version)
    return version


def build_archives():
    paths = []
    expected = station_params()
    for batch in sorted(STORE.glob("[!.]*")):
        path = batch / "receipt.json"
        manifest = path.read_bytes()
        receipts = json.loads(manifest)
        if path.parent.name != hashlib.sha256(manifest).hexdigest() or receipts.keys() != expected.keys():
            raise ValueError(f"Lot incomplet ou altéré : {path}")
        tables = []
        for station in expected:
            tables.append(decode(station, receipts[station], (path.parent / f"{station}.json").read_bytes()))
        table = pa.concat_tables(tables)
        paths.append(publish(table.append_column("capture_id", pa.array([path.parent.name] * len(table))),
                             "open_meteo_hourly"))
    return paths


if __name__ == "__main__":
    print(capture())
