import io
import requests
import pandas as pd

# 1. Configuration des stations et de l'API STAC
STATIONS = ["neu", "cdf", "brl"]  # Neuchâtel, La Chaux-de-Fonds, La Brévine
COLLECTION_URL = (
    "https://data.geo.admin.ch/api/stac/v1/"
    "collections/ch.meteoschweiz.ogd-smn/items"
)

# 2. Paramètres horaires souhaités
PARAMS = {
    "tre200h0": "temperature_C",
    "ure200h0": "humidite_pct",
    "gre000h0": "rayonnement_Wm2",
    "fkl010h0": "vent_ms",
    "rre150h0": "precipitations_mm",
    "sre000h0": "ensoleillement_min",
    "prestah0": "pression_hPa",
    "dkl010h0": "direction_vent_deg",
    "fkl010h1": "rafales_ms",
    "tde200h0": "point_rosee_C",
}

# 3. Bornes temporelles en UTC (compatible Swissgrid / ENTSO-E)
START_DATE = pd.Timestamp("2015-01-01", tz="UTC")
END_DATE = pd.Timestamp.now(tz="UTC")


def fetch_station_hourly(station_id: str) -> pd.DataFrame:
    """Interroge l'item STAC d'une station, télécharge les CSV horaires et vérifie les variables."""
    item_url = f"{COLLECTION_URL}/{station_id}"
    resp = requests.get(item_url, timeout=15)
    resp.raise_for_status()
    assets = resp.json().get("assets", {})

    dfs = []
    for asset_name, asset_info in assets.items():
        # Cible les fichiers horaires (_h_) historiques (2010-2029), récents et du jour
        if f"_{station_id}_h_" in asset_name and asset_name.endswith(".csv"):
            if any(tag in asset_name for tag in ["2010-2019", "2020-2029", "recent", "now"]):
                csv_url = asset_info["href"]
                print(f"Téléchargement : {asset_name}...")

                csv_resp = requests.get(csv_url, timeout=30)
                csv_resp.raise_for_status()

                # Encodage cp1252 officiel MétéoSuisse
                df_part = pd.read_csv(
                    io.BytesIO(csv_resp.content),
                    sep=";",
                    encoding="cp1252",
                    na_values=["", "NA", "-"],
                )
                dfs.append(df_part)

    if not dfs:
        print(f"Aucun fichier trouvé pour {station_id.upper()}.")
        return pd.DataFrame()

    # Fusion des archives et conversion horaire stricte en UTC
    df_station = pd.concat(dfs, ignore_index=True)
    df_station["timestamp"] = pd.to_datetime(
        df_station["reference_timestamp"],
        format="%d.%m.%Y %H:%M",
        errors="coerce",
        utc=True,
    )
    df_station = df_station.dropna(subset=["timestamp"])

    # Filtrage temporel et dédoublonnage (priorité aux données les plus récentes)
    df_station = df_station[
        (df_station["timestamp"] >= START_DATE) & (df_station["timestamp"] <= END_DATE)
    ].drop_duplicates(subset=["timestamp"], keep="last")

    # Contrôle de disponibilité des paramètres pour la station
    available_params = {}
    missing_params = []
    for code, col_name in PARAMS.items():
        if code in df_station.columns and not df_station[code].isna().all():
            available_params[code] = col_name
        else:
            missing_params.append(f"{code} ({col_name})")

    if missing_params:
        print(f"[{station_id.upper()}] Paramètres absents ou vides : {', '.join(missing_params)}")
    else:
        print(f"[{station_id.upper()}] Tous les paramètres ({len(PARAMS)}/10) sont disponibles.")

    # Sélection, renommage et ajout des colonnes manquantes en NaN pour garder un schéma homogène
    cols_to_keep = ["timestamp"] + list(available_params.keys())
    df_station = df_station[cols_to_keep].rename(columns=available_params)

    for col_name in PARAMS.values():
        if col_name not in df_station.columns:
            df_station[col_name] = pd.NA

    df_station["station"] = station_id.upper()
    return df_station


def main():
    all_data = []
    for station in STATIONS:
        print(f"\n--- Traitement de la station {station.upper()} ---")
        df = fetch_station_hourly(station)
        if not df.empty:
            all_data.append(df)

    if all_data:
        final_df = pd.concat(all_data, ignore_index=True)

        # Réorganisation stricte des colonnes et tri chronologique
        cols = ["station", "timestamp"] + list(PARAMS.values())
        final_df = final_df[cols].sort_values(["station", "timestamp"]).reset_index(drop=True)

        output_file = "meteosuisse_horaire_2015_present_utc.csv"
        final_df.to_csv(output_file, index=False)
        print(f"\nTerminé ! {len(final_df)} lignes enregistrées dans '{output_file}'.")
    else:
        print("Aucune donnée récupérée.")


if __name__ == "__main__":
    main()
