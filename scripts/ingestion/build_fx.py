"""Construit les éditions de référence BNS/BCE et leurs vues de change."""
import csv
import hashlib
import io
import json
from datetime import UTC, date, datetime
from decimal import Decimal, InvalidOperation

import pyarrow as pa

from scripts.ingestion.capture_fx import URLS
from scripts.ingestion.weather_storage import ROOT, publish

START = date(2015, 1, 1)
SNB_AUDIT = ROOT / "reports/audit/snb"
ECB_AUDIT = ROOT / "reports/audit/ecb"
RATE_TYPE = pa.decimal128(24, 12)


def records(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def positive_rate(raw):
    if raw == "":
        return None
    try:
        value = Decimal(raw)
    except InvalidOperation:
        raise ValueError(f"Taux illisible : {raw}") from None
    if not value.is_finite() or value <= 0:
        raise ValueError("Taux non positif ou non fini")
    return value


def snb_rows(stream, selected):
    header = csv.reader(stream, delimiter=";")
    if next(header) != ["CubeId", "devkum"]:
        raise ValueError("Cube BNS inattendu")
    field, edition = next(header)
    if field != "PublishingDate" or next(header) or next(header) != ["Date", "D0", "D1", "Value"]:
        raise ValueError("Structure du cube devkum inattendue")
    for line, (month, aggregation, instrument, raw) in enumerate(header, 5):
        day = date.fromisoformat(month + "-01")
        key = f"{aggregation}_{instrument}"
        if key not in selected or day < START:
            continue
        meta = selected[key]
        yield dict(series_key=key, reference_date=day, value_raw=raw, unit=meta["unit"],
                   base_currency=meta["unit"].split()[-1], quote_currency="CHF", frequency="M",
                   instrument=meta["instrument"], aggregation=meta["aggregation"], edition_label=edition,
                   tenor_months={"USD3M": 3, "USD6M": 6}.get(instrument),
                   method_period="before_2018_04" if month < "2018-04" else "from_2018_04",
                   source_line=line)


def ecb_rows(stream):
    for line, r in enumerate(csv.DictReader(stream), 2):
        currency = r["CURRENCY"]
        if (currency not in {"USD", "CHF"} or r["KEY"] != f"EXR.D.{currency}.EUR.SP00.A"
                or (r["FREQ"], r["CURRENCY_DENOM"], r["EXR_TYPE"], r["EXR_SUFFIX"], r["UNIT_MULT"], r["UNIT"])
                != ("D", "EUR", "SP00", "A", "0", currency)):
            raise ValueError(f"Clé SDMX ou convention de cotation modifiée ligne {line}")
        yield dict(series_key=r["KEY"], reference_date=date.fromisoformat(r["TIME_PERIOD"]),
                   value_raw=r["OBS_VALUE"], unit=f"{currency}/EUR", base_currency="EUR",
                   quote_currency=currency, frequency="D", instrument="spot_reference",
                   aggregation="daily_reference", obs_status=r["OBS_STATUS"], obs_conf=r["OBS_CONF"],
                   obs_pre_break=r["OBS_PRE_BREAK"], obs_comment=r["OBS_COM"], source_line=line)


def table_for(source, inputs, version, received, window_end):
    selected = {r["source_series"]: r for r in records(SNB_AUDIT / "selected_series_catalogue.csv")}
    rows = []
    seen = set()
    for path, checksum in inputs:
        payload = path.read_bytes()
        if hashlib.sha256(payload).hexdigest() != checksum:
            raise ValueError(f"Empreinte invalide : {path.name}")
        stream = io.StringIO(payload.decode("utf-8-sig"), newline="")
        decoded = snb_rows(stream, selected) if source == "snb" else ecb_rows(stream)
        for row in decoded:
            key = row["series_key"], row["reference_date"]
            if key in seen or not START <= key[1] <= window_end:
                raise ValueError(f"Clé dupliquée ou hors fenêtre : {key}")
            seen.add(key)
            rows.append({**row, "rate": positive_rate(row["value_raw"]), "snapshot_id": version,
                         "source_id": "SRC-13" if source == "snb" else "SRC-14",
                         "raw_path": str(path.relative_to(ROOT)), "sha256": checksum, "window_end": window_end})
    expected = set(selected) if source == "snb" else {"EXR.D.CHF.EUR.SP00.A", "EXR.D.USD.EUR.SP00.A"}
    if {r["series_key"] for r in rows} != expected:
        raise ValueError(f"{source} : série attendue absente")
    table = pa.Table.from_pylist(rows)
    table = table.set_column(table.schema.get_field_index("rate"), "rate",
                             pa.array([r["rate"] for r in rows], type=RATE_TYPE))
    return table.append_column("available_at", pa.array([received] * len(rows), type=pa.timestamp("us", tz="UTC")))


def build():
    raw = {r["path"]: r["sha256"] for r in records(ROOT / "reports/audit/phase01/raw_manifest.csv")}
    paths = {}
    for source in URLS:
        files = [(ROOT / path, h) for path, h in raw.items() if path.startswith(f"data/raw/{source}/")
                 and (path.endswith(".csv") if source == "ecb" else "-all-" in path and path.endswith(".csv"))]
        end = date(2026, 12, 7) if source == "ecb" else date(2026, 11, 1)
        baseline = table_for(source, files, "phase01", None, end)
        baseline_keys = set(zip(baseline["series_key"].to_pylist(), baseline["reference_date"].to_pylist()))
        paths[source] = [publish(baseline, source, family="fx")]
        for batch in sorted((ROOT / "data/raw" / source / "fx_versions").glob("[!.]*")):
            manifest = (batch / "receipt.json").read_bytes()
            r = json.loads(manifest)
            if (hashlib.sha256(manifest).hexdigest() != batch.name or r["endpoint"] != URLS[source]
                    or r["source"] != source):
                raise ValueError(f"{source} : reçu non conforme")
            params = r["params"]
            if source == "snb":
                if params["fromDate"] != "2015-01":
                    raise ValueError("Début de fenêtre BNS inattendu")
                end = date.fromisoformat(params["toDate"] + "-01")
            else:
                if params["startPeriod"] != START.isoformat():
                    raise ValueError("Début de fenêtre BCE inattendu")
                end = date.fromisoformat(params["endPeriod"])
            received = datetime.fromisoformat(r["retrieved_at"])
            if received.tzinfo is None:
                raise ValueError("Heure de réception sans fuseau")
            table = table_for(source, [(batch / "rates.csv", r["sha256"])], batch.name, received.astimezone(UTC), end)
            captured_keys = set(zip(table["series_key"].to_pylist(), table["reference_date"].to_pylist()))
            if any(day <= end and (series, day) not in captured_keys for series, day in baseline_keys):
                raise ValueError(f"{source} : clés historiques absentes, vérifier la capture avant publication")
            paths[source].append(publish(table, source, family="fx"))
    return paths


def register(db, paths):
    for source, files in paths.items():
        name = f"{source}_fx"
        db.read_parquet([str(p) for p in files]).create_view(f"{name}_versions", replace=True)
        # Une version ultérieure couvre sa fenêtre entière, y compris les retraits.
        db.execute(f"""
            CREATE OR REPLACE MACRO {name}_select(cutoff, include_baseline) AS TABLE
            WITH eligible AS (SELECT * FROM {name}_versions
                              WHERE available_at <= cutoff OR (available_at IS NULL AND include_baseline)),
            versions AS (SELECT DISTINCT snapshot_id, available_at, window_end FROM eligible)
            SELECT e.* FROM eligible e WHERE NOT EXISTS (
                SELECT 1 FROM versions v WHERE v.window_end >= e.reference_date AND
                (coalesce(v.available_at, TIMESTAMPTZ '-infinity'), v.snapshot_id) >
                (coalesce(e.available_at, TIMESTAMPTZ '-infinity'), e.snapshot_id))
        """)
        db.execute(f"CREATE OR REPLACE VIEW {name} AS SELECT * FROM {name}_select(TIMESTAMPTZ 'infinity', true)")
        db.execute(f"CREATE OR REPLACE MACRO {name}_as_of(t) AS TABLE SELECT * FROM {name}_select(t, false)")
    db.read_csv(str(SNB_AUDIT / "series_catalogue.csv"), header=True).create_view("snb_fx_dictionary", replace=True)
    db.execute("""
        CREATE OR REPLACE MACRO ecb_cross_select(cutoff, include_baseline) AS TABLE
        WITH rates AS (SELECT * FROM ecb_fx_select(cutoff, include_baseline))
        SELECT c.reference_date, c.rate / u.rate AS chf_per_usd,
               c.rate AS chf_per_eur, u.rate AS usd_per_eur, c.snapshot_id,
               c.available_at, c.obs_status AS chf_status, u.obs_status AS usd_status,
               c.obs_conf AS chf_conf, u.obs_conf AS usd_conf,
               c.sha256 AS chf_sha256, u.sha256 AS usd_sha256
        FROM rates c JOIN rates u USING(reference_date, snapshot_id)
        WHERE c.quote_currency='CHF' AND u.quote_currency='USD'
    """)
    db.execute("""CREATE OR REPLACE VIEW ecb_chf_per_usd AS
                  SELECT * FROM ecb_cross_select(TIMESTAMPTZ 'infinity', true)""")
    # Le dernier mois du calendrier partiel ne peut pas servir de référence mensuelle complète.
    db.read_csv(str(ECB_AUDIT / "target_calendar.csv"), header=True).create_view("ecb_fx_calendar", replace=True)
    db.execute("""
        CREATE OR REPLACE VIEW fx_monthly_comparison AS
        WITH calendar AS (
            SELECT date, date_trunc('month',date)::DATE AS month_start, expected_publication,
                   max(date) OVER () AS calendar_end FROM ecb_fx_calendar
        ), aligned AS (
            SELECT cal.*, r.chf_per_eur, r.chf_per_usd
            FROM calendar cal LEFT JOIN ecb_chf_per_usd r ON r.reference_date=cal.date
            WHERE last_day(cal.date) <= calendar_end
        ), monthly AS (
            SELECT month_start, count(chf_per_usd) AS publication_days,
                   max(date) FILTER (WHERE expected_publication) AS last_publication,
                   avg(chf_per_eur) AS eur_avg, avg(chf_per_usd) AS usd_avg,
                   arg_max(chf_per_eur,date) AS eur_end, arg_max(chf_per_usd,date) AS usd_end
            FROM aligned GROUP BY month_start
            HAVING count_if(expected_publication <> (chf_per_usd IS NOT NULL))=0
               AND count(chf_per_usd)>0
        )
        SELECT m.month_start, m.publication_days, m.last_publication, b.series_key, b.unit,
               b.aggregation, b.method_period, b.rate AS snb_rate,
               CASE b.series_key WHEN 'M0_EUR1' THEN eur_avg WHEN 'M0_USD1' THEN usd_avg
                    WHEN 'M1_EUR1' THEN eur_end WHEN 'M1_USD1' THEN usd_end END AS ecb_rate,
               ecb_rate - b.rate AS ecb_minus_snb
        FROM monthly m JOIN snb_fx b ON b.reference_date=m.month_start
        WHERE b.instrument='spot_reference'
    """)
