"""Lecture des deux produits OFEN de flux journaliers aux frontières suisses."""
import csv
import io
import re
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

import pyarrow as pa

from scripts.ingestion.weather_storage import publish, read_audited_raw

NEIGHBOURS = ("AT", "DE", "FR", "IT")
ROUTES = [(country, "CH") for country in NEIGHBOURS] + [("CH", country) for country in NEIGHBOURS]
FLOW_COLUMNS = [f"{origin}_{dest}_GWh" for origin, dest in ROUTES]
PROVENANCE = [("source_id", pa.string()), ("data_type", pa.string()), ("observation_date", pa.date32()),
              ("raw_path", pa.string()), ("source_row", pa.int32()), ("sha256", pa.string()),
              ("available_at", pa.timestamp("us", tz="UTC"))]


@dataclass(frozen=True)
class BorderProduct:
    name: str
    raw_path: Path
    source_url: str
    date_column: str
    net_column: str
    scale: int


def read_flows(product, raw, checksum, first, last, expected_gaps):
    reader = csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline=""), strict=True)
    headers = [product.date_column, *FLOW_COLUMNS, product.net_column]
    if next(reader, None) != headers:
        raise ValueError(f"En-tête inattendu pour {product.raw_path}")
    pattern = re.compile(rf"-?[0-9]+(?:\.[0-9]{{1,{product.scale}}})?")
    flows, balances, seen = [], [], set()
    for row in reader:
        if len(row) != len(headers):
            raise ValueError(f"Structure inattendue à la ligne {reader.line_num}")
        day = date.fromisoformat(row[0])
        if row[0] != day.isoformat() or not first <= day <= last or day in seen:
            raise ValueError(f"Date invalide ou dupliquée à la ligne {reader.line_num}")
        seen.add(day)
        common = dict(observation_date=day, source_id="SRC-06", data_type="observation",
                      raw_path=str(product.raw_path), source_row=reader.line_num, sha256=checksum, available_at=None)
        values = {}
        for column, value in zip(headers[1:], row[1:], strict=True):
            if value and not pattern.fullmatch(value):
                raise ValueError(f"Mesure OFEN invalide, ligne {reader.line_num}, colonne {column}")
            values[column] = Decimal(value) if value else None
        imports, exports = [], []
        for (origin, dest), column, value in zip(ROUTES, FLOW_COLUMNS, row[1:-1], strict=True):
            amount = values[column]
            flows.append(dict(common, from_country=origin, to_country=dest, source_column=column,
                              value_raw=value, flow_gwh=amount))
            if dest == "CH":
                imports.append(amount)
            else:
                exports.append(amount)
        inbound = None if None in imports else sum(imports)
        outbound = None if None in exports else sum(exports)
        net = inbound - outbound if inbound is not None and outbound is not None else None
        published = values[product.net_column]
        difference = published - net if published is not None and net is not None else None
        balances.append(dict(common, geography="CH", source_column=product.net_column, value_raw=row[-1],
                             published_net_gwh=published, imports_gwh=inbound, exports_gwh=outbound,
                             calculated_net_gwh=net, difference_gwh=difference))
    calendar = {first + timedelta(days=i) for i in range((last - first).days + 1)}
    if calendar - seen != expected_gaps:
        raise ValueError("Lacunes calendaires différentes de l’édition qualifiée")
    return flows, balances


def build(product, first, last, expected_gaps=frozenset()):
    raw, checksum = read_audited_raw(product.raw_path)
    flows, balances = read_flows(product, raw, checksum, first, last, expected_gaps)
    energy = pa.decimal128(12, product.scale)
    metadata = {"publisher": "OFEN", "source": product.source_url,
                "unit": "GWh", "license": "Redistribution à qualifier"}
    flow_schema = pa.schema(PROVENANCE + [
        ("from_country", pa.string()), ("to_country", pa.string()), ("source_column", pa.string()),
        ("value_raw", pa.string()), ("flow_gwh", energy),
    ], metadata=metadata)
    balance_schema = pa.schema(PROVENANCE + [
        ("geography", pa.string()), ("source_column", pa.string()), ("value_raw", pa.string()),
        ("published_net_gwh", energy), ("imports_gwh", energy), ("exports_gwh", energy),
        ("calculated_net_gwh", energy), ("difference_gwh", energy),
    ], metadata=metadata)
    flow_name = f"{product.name}_border_flows_daily"
    balance_name = f"{product.name}_balance_daily"
    return {
        f"ofen_{flow_name}": publish(pa.Table.from_pylist(flows, schema=flow_schema), flow_name, family="ofen"),
        f"ofen_{balance_name}": publish(pa.Table.from_pylist(balances, schema=balance_schema), balance_name, family="ofen"),
    }
