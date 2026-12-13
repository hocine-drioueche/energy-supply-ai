"""Recette finale hors ligne ; preuves antérieures référencées sans refaire leurs audits."""
import csv
import io
import json
import math
import re
from datetime import UTC, date, datetime, time
from itertools import zip_longest

import duckdb
import pyarrow.parquet as pq
from openpyxl import load_workbook

from scripts.ingestion import (
    build_ofen_production, build_ofs_indicators, build_source_staging, build_world_bank,
)
from scripts.ingestion.weather_storage import ROOT, digest, read_audited_raw

SOURCE_VIEWS = {
    1: ("source_document_pages", "source_id='SRC-01'"),
    2: ("viteos_tariff_pages", "true"), 3: ("swissgrid_quarter_hour", "true"),
    4: ("entsoe_load_versions", "true"), 5: ("ofen_statistics_source_rows", "true"),
    6: ("ofen_electricity_production_published", "true"), 7: ("ofen_reference_prices", "true"),
    8: ("meteosuisse_hourly", "true"), 9: ("open_meteo_hourly", "true"),
    10: ("pronovo_go_transactions", "true"), 11: ("world_bank_monthly", "true"),
    12: ("investing_source_rows_local", "true"), 13: ("snb_fx", "true"),
    14: ("ecb_fx", "true"), 15: ("ofs_energy_indices", "true"),
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def parquet_rows(path):
    for batch in pq.ParquetFile(path).iter_batches(batch_size=10000):
        yield from batch.to_pylist()


def equivalent(actual, expected):
    if expected is None:
        return actual is None or actual == ""
    if isinstance(expected, (date, datetime, time)):
        if isinstance(expected, datetime) and expected.time() == time():
            return actual in (expected.isoformat(), expected.date().isoformat())
        return actual == expected.isoformat()
    if isinstance(expected, (int, float)) and not isinstance(expected, bool):
        return isinstance(actual, (int, float)) and math.isclose(actual, expected, rel_tol=1e-14, abs_tol=1e-12)
    return actual == expected


def check_staging(receipt):
    path = ROOT / receipt["identity"]["raw_path"]
    output = ROOT / receipt["parquet_path"]
    records = parquet_rows(output)
    checked = 0
    require(pq.read_metadata(output).num_rows == receipt["rows"], "Nombre de lignes d'archive différent")
    if receipt["kind"] == "pdf_pages":
        # L'extracteur contrôle aussi le nombre de pages avec pdfinfo.
        from pathlib import Path
        expected = build_source_staging.extract_pages(Path(receipt["identity"]["raw_path"]), receipt["identity"]["sha256"])
        require(pq.read_table(output).equals(expected, check_metadata=True), "Pages PDF différentes")
        return receipt["rows"]
    if path.suffix == ".csv":
        pronovo = receipt["source_id"] == "SRC-10"
        with path.open(encoding="cp1252" if pronovo else "utf-8-sig", newline="") as stream:
            source = csv.reader(stream, delimiter=";" if pronovo else ",", strict=True)
            for number, (row, record) in enumerate(zip_longest(source, records), 1):
                require(row is not None and record is not None, "Nombre de lignes CSV différent")
                require(record["source_row"] == number and record["first_column"] == 1, "Coordonnée CSV différente")
                require(json.loads(record["values_json"]) == row, "Cellule CSV différente")
                require(record["sha256"] == receipt["identity"]["sha256"], "Provenance CSV différente")
                checked += 1
    else:
        book = load_workbook(path, read_only=True, data_only=True)
        try:
            streams, cursors = {}, {}
            for record in records:
                name = record["source_sheet"]
                if name not in streams:
                    streams[name] = iter(book[name].iter_rows(values_only=True))
                    cursors[name] = 0
                expected = None
                while cursors[name] < record["source_row"]:
                    expected = next(streams[name])
                    cursors[name] += 1
                require(expected is not None, "Ligne Excel désordonnée ou dupliquée")
                values = json.loads(record["values_json"])
                first = record["first_column"] - 1
                cells = list(expected[first:first + len(values)])
                cells += [None] * (len(values) - len(cells))
                require(all(equivalent(a, e) for a, e in zip(values, cells)),
                        f"Cellule Excel différente : {name}:{record['source_row']}")
                require(record["sha256"] == receipt["identity"]["sha256"], "Provenance Excel différente")
                checked += 1
        finally:
            book.close()
    require(checked == receipt["rows"], "Archive incomplète")
    return checked


def check_world_bank(paths):
    results = []
    for path in paths:
        table = pq.read_table(path)
        records = table.to_pylist()
        raw_path = records[0]["raw_path"]
        book = load_workbook(ROOT / raw_path, read_only=True, data_only=True)
        try:
            matrices = {name: list(book[name].values) for name in ("Monthly Prices", "Monthly Indices")}
            for row in records:
                cell = matrices[row["source_sheet"]][row["source_row"] - 1][row["source_column"] - 1]
                error = cell in ("#VALUE!", "#N/A", "#REF!", "#DIV/0!", "#NAME?", "#NUM!", "#NULL!")
                expected = None if cell in (None, "", "…", "...", "..") or error else float(cell)
                require(row["value"] == expected, "Valeur World Bank différente")
                require(row["source_error"] == error, "Erreur Excel World Bank non conservée")
                require(row["available_at"] is None, "Disponibilité World Bank indûment renseignée")
        finally:
            book.close()
        keys = {(r["source_sheet"], r["series_name"], r["period_start"]) for r in records}
        require(len(keys) == len(records), "Clé World Bank dupliquée")
        results.append(dict(raw_path=raw_path, rows=len(records), series=len({(r["source_sheet"],r["series_name"]) for r in records}),
                            missing=sum(r["missing_value"] for r in records),
                            source_errors=sum(r["source_error"] for r in records),
                            first=min(r["period_start"] for r in records).isoformat(),
                            last=max(r["period_start"] for r in records).isoformat(),
                            parquet_sha256=digest(path), cell_reconciliation=True))
    return results


def check_ofs(paths):
    results = {}
    books = {}
    try:
        for product, path in paths.items():
            records = pq.read_table(path).to_pylist()
            for row in records:
                if row["raw_path"] not in books:
                    book = load_workbook(ROOT / row["raw_path"], read_only=False, data_only=True)
                    books[row["raw_path"]] = book
                cell = books[row["raw_path"]][row["source_sheet"]].cell(row["source_row"], row["source_column"]).value
                require(cell in (None, "", "*", "…", "...", "-") if row["missing_value"]
                        else equivalent(row["value"], cell), "Valeur OFS différente")
            results[product] = dict(rows=len(records), missing=sum(r["missing_value"] for r in records),
                                    parquet_sha256=digest(path), cell_reconciliation=True)
    finally:
        for book in books.values():
            book.close()
    return results


def check_production(paths):
    path = next(iter(paths.values()))
    records = pq.read_table(path).to_pylist()
    raw, checksum = read_audited_raw(build_ofen_production.RAW_PATH)
    source = csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))
    for i, (row, record) in enumerate(zip_longest(source, records), 2):
        require(row is not None and record is not None, "Production incomplète")
        expected = None if row["Produktion_GWh"] == "" else float(row["Produktion_GWh"])
        require((record["target_date"].isoformat(), record["energy_source_raw"], record["value_raw"],
                 record["production_gwh"], record["source_row"], record["sha256"]) ==
                (row["Datum"], row["Energietraeger"], row["Produktion_GWh"], expected, i, checksum),
                "Cellule de production différente")
    return dict(rows=len(records), missing=sum(r["missing_value"] for r in records),
                after_audit_reference=sum(r["after_audit_reference"] for r in records),
                reference_date=build_ofen_production.REFERENCE_DATE.isoformat(),
                parquet_sha256=digest(path), cell_reconciliation=True)


def main():
    receipts = build_source_staging.build()
    staging_checks = []
    for receipt in receipts:
        checked = check_staging(receipt)
        # Aucun contenu de cotation dans le rapport, y compris les dérivés Investing.
        staging_checks.append(dict(source_id=receipt["source_id"], kind=receipt["kind"],
                                   raw_path=receipt["identity"]["raw_path"], rows=checked,
                                   parquet_sha256=receipt["parquet_sha256"], reconciliation=True))
    print(json.dumps({"staging_reconciled": len(staging_checks)}), flush=True)
    world_bank = build_world_bank.build()
    indicators = build_ofs_indicators.build()
    production = build_ofen_production.build()
    results = dict(world_bank=check_world_bank(world_bank), ofs=check_ofs(indicators),
                   production=check_production(production))
    # Rejeu des nouveaux transformateurs, sans réexécuter les anciens audits validés.
    require(build_source_staging.build() == receipts, "Archives de rejeu différentes")
    require(build_world_bank.build() == world_bank, "Rejeu World Bank différent")
    require(build_ofs_indicators.build() == indicators, "Rejeu OFS différent")
    require(build_ofen_production.build() == production, "Rejeu production différent")
    with (ROOT / "reports/audit/phase01/raw_manifest.csv").open(newline="") as stream:
        raw_manifest = list(csv.DictReader(stream))
    for row in raw_manifest:
        path = ROOT / row["path"]
        require(path.stat().st_size == int(row["bytes"]) and digest(path) == row["sha256"], "Brut initial altéré")
    with duckdb.connect(str(ROOT / "data/processed/energy_supply.duckdb"), read_only=True) as db:
        db.execute("SET threads=2")
        db.execute("SET memory_limit='1GB'")
        views = [r[0] for r in db.execute("SELECT view_name FROM duckdb_views() WHERE NOT internal ORDER BY view_name").fetchall()]
        counts = {name: db.execute('SELECT count(*) FROM "' + name.replace('"', '""') + '"').fetchone()[0]
                  for name in views}
        covered_sources = {}
        for source_id, (view, condition) in SOURCE_VIEWS.items():
            count = db.execute(f"SELECT count(*) FROM {view} WHERE {condition}").fetchone()[0]
            require(count > 0, f"Source non représentée : {source_id}")
            covered_sources[f"SRC-{source_id:02d}"] = dict(view=view, rows=count)
        require(counts["source_table_rows"] == sum(r["rows"] for r in receipts if r["kind"] == "source_rows"), "Catalogue d'archives incomplet")
        require(counts["source_document_pages"] == sum(r["rows"] for r in receipts if r["kind"] == "pdf_pages"), "Catalogue documentaire incomplet")
        # Force les conversions des six champs GO, pas uniquement count(*) optimisé.
        fields = ["emission_kwh", "cancellation_ch_kwh", "ex_domain_cancellation_unit_unqualified",
                  "export_kwh", "import_kwh", "expiration_kwh"]
        sums = ",".join(f"count({field})" for field in fields)
        go = db.execute(f"SELECT count(*), {sums}, count(available_at), min(evaluated_on), max(evaluated_on), "
                        "count(*) FILTER(WHERE transaction_at_raw <> '' AND transaction_at_local_unqualified IS NULL), "
                        "count(*) FILTER(WHERE production_month_raw <> '' AND production_month IS NULL) "
                        "FROM pronovo_go_transactions").fetchone()
        require(all(count == go[0] for count in go[1:7]) and go[7] == 0 and go[-2:] == (0, 0), "GO : valeur absente ou date invalide")
        require(counts["pronovo_go_transactions"] == sum(r["rows"] - 4 for r in receipts if '/guarantees_of_origin/' in r["identity"]["raw_path"]), "GO incomplet")
        require(db.execute("SELECT count(*) FROM (SELECT supplier_id, reporting_year FROM pronovo_supplier_annual_mix "
                           "GROUP BY ALL HAVING count(*)>1)").fetchone()[0] == 0, "Clé fournisseur annuelle dupliquée")
        require(db.execute("SELECT count(value) FROM pronovo_supplier_indicators").fetchone()[0] > 0, "Indicateurs fournisseurs absents")
        results["pronovo"] = dict(transaction_rows=go[0], numeric_fields_checked=6, unknown_availability=go[0],
                                  evaluated_on=str(go[8]), supplier_rows=counts["pronovo_supplier_annual_mix"],
                                  indicator_rows=counts["pronovo_supplier_indicators"], signed_corrections_preserved=True)
    existing_reports = sorted(p for p in (ROOT / "reports/phase02").glob("*.json"))
    requirements = (ROOT / "docs/02_business_requirements.md").read_text()
    requirement_ids = re.findall(r"\| ((?:EDM|FOR|MKT|OPS|RSK|TAR|GRE|AI)-\d{2}) \|", requirements)
    modules = re.findall(r"^### (M\d{2}) -", requirements, flags=re.MULTILINE)
    require(len(requirement_ids) == len(set(requirement_ids)) == 69 and len(set(modules)) == 8,
            "Périmètre des exigences modifié")
    report = dict(created_at=datetime.now(UTC).isoformat(), status="passed_with_documented_reservations",
                  raw_files_preserved=len(raw_manifest), deterministic_replay=True,
                  staging=staging_checks, new_products=results, catalog_rows=counts,
                  covered_sources=covered_sources, modules=len(modules), requirements=len(requirement_ids),
                  previous_evidence=[dict(path=str(p.relative_to(ROOT)), sha256=digest(p)) for p in existing_reports],
                  restrictions=["Usage local des archives et dérivés ; droits par fournisseur",
                                "A44 non intégré : réserve héritée de phase 01",
                                "Staging ne vaut pas qualification des unités, dates d'effet ou règles réglementaires",
                                "Disponibilité inconnue : pas de backtest opérationnel point-in-time",
                                "Production OFEN : statut réalisé/estimé non qualifié",
                                "Portefeuilles et positions Viteos exclusivement simulés"])
    target = ROOT / "reports/phase02/completion" / datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ")
    target.mkdir(parents=True, exist_ok=False)
    (target / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(dict(report=str((target / "report.json").relative_to(ROOT)), raw_preserved=len(raw_manifest),
                          views=len(counts), status=report["status"])), flush=True)


if __name__ == "__main__":
    main()
