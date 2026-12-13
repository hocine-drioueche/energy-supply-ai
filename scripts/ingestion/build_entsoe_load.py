"""Normalisation des documents A65, avec conservation du point XML et de sa version."""
import hashlib
import json
import math
import xml.etree.ElementTree as ET
from datetime import UTC, datetime, timedelta

import pyarrow as pa

from scripts.ingestion.capture_entsoe_load import API, CH, PRODUCTS, STORE
from scripts.ingestion.weather_storage import publish

STEPS = {"PT15M": timedelta(minutes=15), "PT30M": timedelta(minutes=30), "PT60M": timedelta(hours=1)}


def field(node, name):
    text = node.findtext("/".join("{*}" + part for part in name.split("/")))
    if not text or not text.strip():
        raise ValueError(f"Champ XML absent : {name}")
    return text.strip()


def utc(text):
    stamp = datetime.fromisoformat(text)
    if stamp.tzinfo is None:
        raise ValueError("Horodatage sans fuseau")
    return stamp.astimezone(UTC)


def period_points(period, curve):
    resolution = field(period, "resolution")
    step = STEPS[resolution]
    start, end = [utc(field(period, f"timeInterval/{key}")) for key in ("start", "end")]
    count, remainder = divmod(end - start, step)
    if remainder or not 1 <= count <= 366 * 96:
        raise ValueError("Durée de période ou résolution incohérente")
    points = {}
    for point in period.findall("{*}Point"):
        position = int(field(point, "position"))
        if position in points or not 1 <= position <= count:
            raise ValueError("Position dupliquée ou hors période")
        raw = field(point, "quantity")
        if not math.isfinite(float(raw)):
            raise ValueError("Quantité non finie")
        points[position] = raw
    positions = sorted(points)
    for index, position in enumerate(positions):
        after = position + 1
        if curve == "A03":
            after = positions[index + 1] if index + 1 < len(positions) else count + 1
        for slot in range(position, after):
            stamp = start + (slot - 1) * step
            yield {"period_start": stamp, "period_end": stamp + step, "resolution": resolution,
                   "xml_period_start": start, "xml_position": position, "slot_position": slot,
                   "quantity_raw": points[position], "load_mw": float(points[position])}


def decode(raw, receipt, capture_id):
    product = receipt["product"]
    params = receipt["params"]
    root = ET.fromstring(raw)
    if (root.tag.split("}")[-1] != "GL_MarketDocument" or field(root, "type") != "A65"
            or field(root, "process.processType") != PRODUCTS[product] or params != {
                "documentType": "A65", "processType": PRODUCTS[product], "outBiddingZone_Domain": CH,
                "periodStart": params["periodStart"], "periodEnd": params["periodEnd"]}):
        raise ValueError("Produit de charge incohérent")
    start, end = [datetime.strptime(params[key], "%Y%m%d%H%M").replace(tzinfo=UTC)
                  for key in ("periodStart", "periodEnd")]
    created = utc(field(root, "createdDateTime"))
    retrieved = utc(receipt["retrieved_at"])
    base = {"source_id": "SRC-04", "product": product, "process_type": PRODUCTS[product], "zone": CH,
            "document_id": field(root, "mRID"), "document_revision": int(field(root, "revisionNumber")),
            "document_created_at": created, "available_at": retrieved, "capture_id": capture_id,
            "source_sha256": receipt["sha256"], "window_start": start, "window_end": end}
    rows = []
    for series in root.findall("{*}TimeSeries"):
        curve = field(series, "curveType")
        if (curve not in ("A01", "A03") or field(series, "outBiddingZone_Domain.mRID") != CH
                or field(series, "quantity_Measure_Unit.name") != "MAW" or
                field(series, "businessType") != "A04" or field(series, "objectAggregation") != "A01"):
            raise ValueError("Série, courbe, zone ou unité de charge inattendue")
        meta = {**base, "series_id": field(series, "mRID"), "curve_type": curve, "unit_raw": "MAW"}
        for period in series.findall("{*}Period"):
            for point in period_points(period, curve):
                if not start <= point["period_start"] < point["period_end"] <= end:
                    raise ValueError("Point hors fenêtre")
                rows.append({**meta, **point})
    rows.sort(key=lambda r: r["period_start"])
    if not rows or any(a["period_end"] > b["period_start"] for a, b in zip(rows, rows[1:])):
        raise ValueError("Document vide ou périodes superposées")
    return pa.Table.from_pylist(rows).replace_schema_metadata(
        {"producer": "ENTSO-E Transparency Platform", "zone": CH, "unit": "MW",
         "availability": "UTC de réception locale", "redistribution": "à vérifier par produit"})


def build():
    paths = []
    for directory in sorted(STORE.glob("[!.]*")):
        manifest = (directory / "receipt.json").read_bytes()
        receipt = json.loads(manifest)
        raw = (directory / "load.xml").read_bytes()
        if (hashlib.sha256(manifest).hexdigest() != directory.name or receipt["endpoint"] != API
                or receipt["bytes"] != len(raw) or hashlib.sha256(raw).hexdigest() != receipt["sha256"]):
            raise ValueError(f"Archive ENTSO-E altérée : {directory.name}")
        paths.append(publish(decode(raw, receipt, directory.name), "load", family="entsoe"))
    return paths


def register(connection, paths):
    if not paths:
        if connection.execute("SELECT count(*) FROM duckdb_views() WHERE view_name='entsoe_load_versions'").fetchone()[0]:
            raise ValueError("Archives ENTSO-E absentes pour un lot déjà publié")
        return
    connection.read_parquet([str(p) for p in paths]).create_view("entsoe_load_versions", replace=True)
    # La nouvelle extraction remplace toute sa fenêtre, y compris les trous éventuels.
    connection.execute("""
        CREATE OR REPLACE MACRO entsoe_load_as_of(cutoff) AS TABLE
        WITH candidates AS (SELECT * FROM entsoe_load_versions WHERE available_at <= cutoff),
        snapshots AS (SELECT DISTINCT product, capture_id, available_at, window_start, window_end FROM candidates)
        SELECT c.* FROM candidates c WHERE NOT EXISTS (
            SELECT 1 FROM snapshots s WHERE s.product = c.product
              AND (s.available_at, s.capture_id) > (c.available_at, c.capture_id)
              AND s.window_start < c.period_end AND s.window_end > c.period_start
        )
    """)
    for product in PRODUCTS:
        connection.execute(f"""
            CREATE OR REPLACE VIEW entsoe_{product}_load AS
            SELECT * FROM entsoe_load_as_of(TIMESTAMPTZ 'infinity') WHERE product = '{product}'
        """)
    connection.execute("""
        CREATE OR REPLACE MACRO entsoe_day_ahead_as_of(decision_at) AS TABLE
        SELECT * FROM entsoe_load_as_of(decision_at)
        WHERE product='day_ahead' AND period_start >= decision_at
    """)
