"""Vues Pronovo locales : corrections signées et cohortes sans dédoublonnage indu."""


def cell(index, alias="s"):
    return f"json_extract_string({alias}.values_json, '$[{index}]')"


def register(connection):
    selections = [
        "s.raw_path", "s.sha256", "s.source_row", "s.available_at", "s.source_id",
        "regexp_extract(s.raw_path, '2025 Q([1-4])', 1)::SMALLINT AS production_quarter",
        "2025::SMALLINT AS production_year",
        f"{cell(1)} AS energy_source_raw", f"{cell(2)} AS country_raw",
        f"{cell(3)} AS import_from_raw", f"{cell(4)} AS export_to_raw",
        f"{cell(13)} AS beneficiary_country_raw",
        f"{cell(11)} AS transaction_at_raw",
        f"try_strptime(nullif({cell(11)}, ''), '%d.%m.%Y %H:%M') AS transaction_at_local_unqualified",
        f"{cell(12)} AS production_month_raw",
        f"try_strptime(nullif({cell(12)}, ''), '%m.%Y')::DATE AS production_month",
        "strptime(regexp_extract(h.values_json, '[0-9]{2}\\.[0-9]{2}\\.[0-9]{4}', 0), "
        "'%d.%m.%Y')::DATE AS evaluated_on",
    ]
    for index, name in [(5, "emission_kwh"), (6, "cancellation_ch_kwh"),
                        (7, "ex_domain_cancellation_unit_unqualified"), (8, "export_kwh"),
                        (9, "import_kwh"), (10, "expiration_kwh")]:
        # CAST échoue sur une valeur invalide ; le signe n'est jamais supprimé.
        selections.extend([f"{cell(index)} AS {name}_raw",
                           f"CASE WHEN {cell(index)} = '' THEN NULL "
                           f"WHEN regexp_full_match({cell(index)}, '-?[0-9]+(\\.[0-9]{{1,9}})?') "
                           f"THEN CAST({cell(index)} AS DECIMAL(38,9)) "
                           f"ELSE error('Invalid GO decimal') END AS {name}"])
    connection.execute("CREATE OR REPLACE VIEW pronovo_go_transactions AS SELECT " +
                       ", ".join(selections) + " FROM pronovo_source_rows s "
                       "JOIN pronovo_source_rows h ON h.raw_path=s.raw_path AND h.source_row=1 "
                       "WHERE s.raw_path LIKE '%/guarantees_of_origin/%' AND s.source_row > 4")
    connection.execute("""
        CREATE OR REPLACE VIEW pronovo_supplier_annual_mix AS
        SELECT s.raw_path, s.sha256, s.source_row, s.available_at, s.source_id,
               CAST(json_extract_string(s.values_json, '$[0]') AS BIGINT) AS supplier_id,
               json_extract_string(s.values_json, '$[1]') AS supplier_name,
               CAST(json_extract_string(s.values_json, '$[11]') AS SMALLINT) AS reporting_year,
               CAST(nullif(json_extract_string(s.values_json, '$[12]'), '') AS DOUBLE) AS delivered_kwh,
               s.values_json, s.cell_types_json
        FROM pronovo_source_rows s
        WHERE raw_path LIKE '%/supplier_mix/%' AND source_row > 1
    """)
    connection.execute("""
        CREATE OR REPLACE VIEW pronovo_supplier_indicators AS
        SELECT s.raw_path, s.sha256, s.source_row, s.supplier_id, s.supplier_name,
               s.reporting_year, s.delivered_kwh, s.available_at,
               CAST(j.key AS INTEGER) + 1 AS source_column,
               json_extract_string(h.values_json, '$[' || j.key || ']') AS indicator_raw,
               json_extract_string(j.value, '$') AS value_raw,
               CAST(nullif(json_extract_string(j.value, '$'), '') AS DOUBLE) AS value,
               CASE WHEN CAST(j.key AS INTEGER) = 37 THEN 'g/kWh'
                    WHEN CAST(j.key AS INTEGER) = 38 THEN 'mg/kWh' ELSE '%' END AS unit
        FROM pronovo_supplier_annual_mix s
        JOIN pronovo_source_rows h ON h.raw_path=s.raw_path AND h.source_row=1,
             json_each(s.values_json) j
        WHERE CAST(j.key AS INTEGER) BETWEEN 13 AND 38
    """)
