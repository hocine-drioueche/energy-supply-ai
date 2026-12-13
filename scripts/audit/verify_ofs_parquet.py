"""Conserve les champs lexicaux du CSV d'audit et vérifie chaque groupe en ordre."""
import csv
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import pyarrow as pa
import pyarrow.csv as arrow_csv
import pyarrow.parquet as pq

source = Path("reports/audit/ofs/inflation_all_comparisons.csv")
target = Path("reports/audit/phase01") / source.with_suffix(".parquet").name
with source.open(encoding="utf-8-sig", newline="") as stream:
    names = next(csv.reader(stream))
options = arrow_csv.ConvertOptions(column_types={n: pa.string() for n in names},
                                   strings_can_be_null=False)
with TemporaryDirectory(dir=target.parent) as temp:
    candidate = Path(temp) / target.name
    if target.exists():
        candidate = target
    else:
        with arrow_csv.open_csv(source, convert_options=options) as reader:
            with pq.ParquetWriter(candidate, reader.schema, compression="zstd") as writer:
                for batch in reader:
                    writer.write_batch(batch)
    rows = 0
    with pq.ParquetFile(candidate) as parquet, arrow_csv.open_csv(source, convert_options=options) as reader:
        if parquet.schema_arrow != reader.schema:
            raise ValueError("Schéma divergent")
        for index, batch in zip(range(parquet.num_row_groups), reader, strict=True):
            if not parquet.read_row_group(index).equals(pa.Table.from_batches([batch])):
                raise ValueError(f"Groupe divergent {index}")
            rows += batch.num_rows
    with source.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if candidate != target:
        # La création du lien échoue si un autre processus a déjà publié le fichier.
        target.hardlink_to(candidate)
    print(json.dumps(dict(rows=rows, columns=len(names), csv_bytes=source.stat().st_size,
                          parquet_bytes=target.stat().st_size, csv_sha256=digest, pyarrow=pa.__version__)))
