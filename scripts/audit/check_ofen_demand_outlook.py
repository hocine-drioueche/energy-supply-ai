"""Recette ciblée hors ligne, réconciliation des cellules et rejeu immuable."""
import csv
import io
import json

import duckdb
import pyarrow.parquet as pq

from scripts.ingestion.build_ofen_demand_outlook import PRODUCTS, build
from scripts.ingestion.weather_storage import ROOT, digest, read_audited_raw


def main():
    paths = build()
    hashes = {name: digest(path) for name, path in paths.items()}
    results = {}
    for name, path in paths.items():
        table = pq.read_table(path)
        rows = table.to_pylist()
        raw_path = rows[0]["raw_path"]
        raw, checksum = read_audited_raw(raw_path)
        source = list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))
        columns = PRODUCTS[name][1]
        expected = [(line + 2, row["Datum"], column, row[column], int(row[column]))
                    for line, row in enumerate(source) for column in columns]
        actual = [(r["source_row"], r["target_date"].isoformat(), r["source_column"],
                   r["value_raw"], r["consumption_gwh"]) for r in rows]
        if actual != expected or any(r["sha256"] != checksum for r in rows):
            raise ValueError(f"Réconciliation échouée : {name}")
        if any(r["available_at"] is not None or r["issued_at"] is not None for r in rows):
            raise ValueError("Disponibilité historique indûment renseignée")
        results[name] = dict(rows=len(rows), target_dates=len(source), first=source[0]["Datum"],
                             last=source[-1]["Datum"], raw_sha256=checksum, parquet_sha256=hashes[name],
                             cell_reconciliation=True, historical_availability="unknown")
    replay = build()
    if {name: digest(path) for name, path in replay.items()} != hashes:
        raise ValueError("Rejeu non identique")
    # Seules les deux nouvelles vues sont activées : les lots validés ne sont pas reconstruits.
    with duckdb.connect(str(ROOT / "data/processed/energy_supply.duckdb")) as db:
        db.execute("BEGIN TRANSACTION").fetchall()
        for name, path in paths.items():
            quoted_path = str(path).replace("'", "''")
            db.execute(f"CREATE OR REPLACE VIEW {name} AS SELECT * FROM read_parquet('{quoted_path}')").fetchall()
            if db.execute(f"SELECT count(*) FROM {name}").fetchone()[0] != results[name]["rows"]:
                raise ValueError("Vue incomplète")
        db.commit()
    report = dict(products=results, deterministic_replay=True,
                  limitations=["Date cible sans heure d'émission ni première disponibilité historique",
                               "Min/Max publiés : niveau de confiance et méthode non qualifiés",
                               "Consommation nationale estimée et finale prévue : périmètres distincts",
                               "Aucune évaluation prédictive point-in-time autorisée sur ce seul historique"])
    target = ROOT / "reports/phase02/ofen_demand_outlook_20261213.json"
    content = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if target.exists():
        if target.read_text() != content:
            raise ValueError("Rapport existant différent : choisir un nouvel emplacement")
    else:
        with target.open("x") as stream:
            stream.write(content)
    print(json.dumps({"report": str(target.relative_to(ROOT)), "rows": {n: r["rows"] for n, r in results.items()},
                      "reconciliation": True, "replay": True}, ensure_ascii=False))


if __name__ == "__main__":
    main()
