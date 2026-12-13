"""Construit les vues DuckDB sur les versions locales réconciliées."""
import json

import duckdb

from scripts.ingestion import (
    build_entsoe_load, build_fx, build_meteosuisse, build_ofen_baseload, build_ofen_consumption,
    build_ofen_demand_outlook, build_ofen_electricity_flows, build_ofen_gas_flows,
    build_ofen_gas_monthly, build_ofen_gas_storage, build_ofen_reference,
    build_ofs_prices, build_swissgrid, open_meteo, build_ofen_production,
    build_source_staging, build_world_bank, build_ofs_indicators, pronovo_views,
)


def forecast_views(connection, paths):
    if not paths:
        if connection.execute("SELECT count(*) FROM duckdb_views() WHERE view_name='open_meteo_hourly'").fetchone()[0]:
            raise ValueError("Archives météo absentes pour une vue déjà publiée")
        return
    connection.read_parquet([str(p) for p in paths]).create_view("open_meteo_hourly", replace=True)
    connection.execute("""
        CREATE OR REPLACE MACRO forecast_as_of(decision_at) AS TABLE
        SELECT * FROM open_meteo_hourly
        WHERE available_at <= decision_at AND valid_at > decision_at
        QUALIFY row_number() OVER (
            PARTITION BY station, model_name, valid_at
            ORDER BY available_at DESC, capture_id DESC
        ) = 1
    """)


def main():
    staging = build_source_staging.build()
    world_bank = build_world_bank.build()
    indicators = build_ofs_indicators.build()
    production = build_ofen_production.build()
    fx_versions = build_fx.build()
    ofen_prices = build_ofen_reference.build()
    baseload = build_ofen_baseload.build()
    consumption = build_ofen_consumption.build()
    demand_outlook = build_ofen_demand_outlook.build()
    gas_storage = build_ofen_gas_storage.build()
    gas_flows = build_ofen_gas_flows.build()
    electricity_flows = build_ofen_electricity_flows.build()
    gas_monthly = build_ofen_gas_monthly.build()
    grid = build_swissgrid.build()
    prices = build_ofs_prices.build()
    observations = build_meteosuisse.build()
    forecasts = open_meteo.build_archives()
    load_versions = build_entsoe_load.build()
    manifest = json.loads((grid / "manifest.json").read_text())
    database = build_swissgrid.ROOT / "data/processed/energy_supply.duckdb"
    # Les chemins exacts empêchent le cumul de plusieurs éditions du même tableau.
    with duckdb.connect(str(database)) as connection:
        connection.begin()
        for name, path in (observations | gas_flows | electricity_flows | demand_outlook | production | indicators).items():
            connection.read_parquet(str(path)).create_view(name, replace=True)
        build_source_staging.register(connection, staging)
        build_world_bank.register(connection, world_bank)
        pronovo_views.register(connection)
        build_ofen_gas_monthly.register(connection, gas_monthly)
        forecast_views(connection, forecasts)
        build_entsoe_load.register(connection, load_versions)
        build_fx.register(connection, fx_versions)
        build_ofen_reference.register(connection, ofen_prices)
        connection.read_parquet(str(baseload)).create_view("ofen_baseload_daily", replace=True)
        connection.read_parquet(str(gas_storage)).create_view("ofen_gas_storage_daily", replace=True)
        connection.read_parquet([str(grid / f"{year['year']}.parquet") for year in manifest["years"]],
                                filename=True).create_view("swissgrid_quarter_hour", replace=True)
        connection.read_parquet(str(prices)).create_view("ofs_monthly_energy_prices", replace=True)
        connection.read_csv(str(build_swissgrid.AUDIT / "schema_inventory.csv"),
                            header=True).create_view("swissgrid_dictionary", replace=True)
        connection.execute("CREATE OR REPLACE TABLE swissgrid_provenance "
                           "(filename VARCHAR PRIMARY KEY, source_id VARCHAR, sheet VARCHAR, "
                           "raw_path VARCHAR, sha256 VARCHAR, available_at TIMESTAMPTZ)")
        connection.executemany("INSERT INTO swissgrid_provenance VALUES (?, ?, ?, ?, ?, NULL)", [
            (str(grid / f"{year['year']}.parquet"), "SRC-03", build_swissgrid.SHEET,
             year["raw_path"], manifest["identity"]["inputs"][year["raw_path"]]) for year in manifest["years"]
        ])
        build_ofen_consumption.register(connection, consumption)
        counts = connection.execute("""
            SELECT (SELECT count(*) FROM swissgrid_quarter_hour JOIN swissgrid_provenance USING (filename)),
                   (SELECT count(*) FROM ofs_monthly_energy_prices)
        """).fetchone()
        if counts[0] != manifest["rows"] or not counts[1]:
            raise ValueError(f"Vues incomplètes : {counts}")
        connection.commit()
    print(database)


if __name__ == "__main__":
    main()
