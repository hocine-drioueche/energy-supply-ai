"""Restitution locale des résultats et contrats d'usage, sans publication externe."""
from html import escape

import pandas as pd


SOURCE_SCOPE = [
    ("SRC-01", "M06,M08", "documentary_inventory", "Rapports publics ; pas de portefeuille interne"),
    ("SRC-02", "M06", "documentary_inventory", "Grilles en pages ; dates d'effet non qualifiées"),
    ("SRC-03", "M01,M02,M04,M05,M07", "explored_2015_2024", "CH et NE distincts ; disponibilité historique inconnue"),
    ("SRC-04", "M02,M04", "retrospective_errors_only", "Archives réalisées/prévues ; A44 non intégré"),
    ("SRC-05", "M02,M03,M07", "deferred_unqualified_units", "Tableaux en staging ; PCI/PCS et périmètre à qualifier"),
    ("SRC-06", "M03,M05", "qualified_products_explored", "Production non qualifiée exclue ; stocks non sommés sur le temps"),
    ("SRC-07", "M03,M07", "monthly_reference_context", "Quatre filières mesurées ; pas tout le mix CH"),
    ("SRC-08", "M02,M03", "hourly_station_samples", "Stations régionales ; NBCN non utilisé, unités à qualifier"),
    ("SRC-09", "M02,M04", "deferred_insufficient_run_history", "Captures prospectives 2026 insuffisantes pour une EDA historique des runs"),
    ("SRC-10", "M07", "supplier_mix_2015_2024", "GO 2025 hors fenêtre ; aucun volume détenu déduit"),
    ("SRC-11", "M03,M05", "monthly_context", "Gaz Europe depuis avril 2015 ; maturité TTF non qualifiée"),
    ("SRC-12", "M03,M05", "deferred_rights_and_contract", "Investing local ; pas de nouvelle analyse ou export de cotations"),
    ("SRC-13", "M03,M05", "monthly_fx_context", "Méthode attachée à la série ; aucune disponibilité en début de mois inférée"),
    ("SRC-14", "M03,M05", "phase02_evidence_reused", "Comparaisons BCE/BNS déjà validées ; pas de répétition de l'audit"),
    ("SRC-15", "M03,M06", "retail_profiles_and_indices", "Prix nationaux par profil ; pas des tarifs Viteos ou coûts d'achat"),
]

FEATURES = [
    dict(name="ne_daily_consumption_mwh", role="primary_target", source="Swissgrid C36", scope="Canton NE",
         timing="Énergie du prochain jour civil Europe/Zurich ; 23/24/25 heures", usage="retrospective_research"),
    dict(name="ch_final_daily_consumption_mwh", role="secondary_target", source="Swissgrid C1", scope="Bloc de réglage CH",
         timing="Périmètre distinct de NE et de Viteos", usage="retrospective_research"),
    dict(name="civil_calendar", role="candidate", source="Calendrier déterministe", scope="Europe/Zurich",
         timing="Jour de semaine, mois et durée du jour cible connus avant livraison", usage="known_in_advance"),
    dict(name="load_lags", role="candidate", source="Cible historique versionnée", scope="Même cible",
         timing="Retards 1/7/14/28 jours civils ; moyenne glissante décalée avant la cible", usage="availability_unproven_retrospective_only"),
    dict(name="temperature_forecast_as_of", role="future_candidate", source="Open-Meteo captures", scope="Stations régionales",
         timing="Dernière capture reçue avant décision, heure de validité future ; historique insuffisant", usage="prospective_only"),
    dict(name="target_day_observed_temperature", role="oracle_diagnostic_only", source="MétéoSuisse", scope="Stations régionales",
         timing="Contemporaine à la cible, donc indisponible pour prévoir la veille", usage="forbidden_operational_predictor"),
    dict(name="target_day_realized_load_or_flows", role="excluded", source="Swissgrid/ENTSO-E/OFEN", scope="Selon source",
         timing="Information réalisée pendant ou après la livraison", usage="forbidden_contemporaneous_predictor"),
    dict(name="monthly_prices_indices_fx", role="conditional_context", source="OFS/World Bank/BNS", scope="National/international",
         timing="Date de publication nécessaire ; pas de report d'un mois réalisé sur son début", usage="not_eligible_until_availability_qualified"),
    dict(name="gas_net_import_monthly_gwh", role="secondary_optional_proxy", source="OFEN ASIG", scope="CH",
         timing="Importations nettes, pas une mesure de consommation finale", usage="separate_problem_after_business_review"),
    dict(name="investing_or_unqualified_production", role="excluded", source="SRC-12/OFEN production", scope="Non qualifié",
         timing="Droits, contrat ou statut réalisé/estimé non établis", usage="excluded"),
]


def write_report(out, summary):
    scope = pd.DataFrame(SOURCE_SCOPE, columns=["source_id", "modules", "status", "limitation"])
    out.table("source_eligibility", scope)
    out.table("phase04_feature_contract", pd.DataFrame(FEATURES))
    annual = pd.DataFrame(summary["electricity"]["series"])
    changes = []
    for column in ("ch_final_mwh", "ne_consumption_mwh"):
        rows = annual.loc[annual.series.eq(column)].set_index("year")
        first, last = rows.loc[2015, "energy_mwh"], rows.loc[2024, "energy_mwh"]
        changes.append(f"{column} : variation d'énergie annuelle 2015–2024 = {100*(last/first-1):.2f} %.")
    weather = pd.DataFrame(summary["weather"])
    weather_ne = weather.loc[weather.target.eq("ne_consumption_mwh"), ["station", "method", "pairs", "pearson", "spearman"]]
    forecast = summary["entsoe_forecast"]
    diagnostics = summary["electricity"]["calendar_diagnostics"]
    season_text = " ".join(f"{row['series']} : puissance moyenne DJF supérieure à JJA de {row['winter_vs_summer_pct']:.2f} %, "
                           f"week-end vs jours ouvrés {row['weekend_vs_weekday_pct']:.2f} %." for row in diagnostics)
    selected_weather = weather.loc[weather.station.eq("NEU") & weather.target.eq("ne_consumption_mwh")].set_index("method")
    weather_text = (f"Pour la station NEU et la consommation NE, Pearson passe de {selected_weather.loc['levels', 'pearson']:.3f} "
                    f"en niveaux à {selected_weather.loc['within_year_month_weekday', 'pearson']:.3f} après centrage calendaire, "
                    f"et {selected_weather.loc['daily_changes', 'pearson']:.3f} en différences quotidiennes. ")
    correlations = pd.read_csv(out.path / "tables/market_descriptive_correlations.csv")
    spot_gas = correlations.loc[correlations.left.eq("spot_monthly_delta_eur_mwh") &
                               correlations.right.eq("gas_europe_monthly_log_change_usd")].set_index("period")
    market_text = (f"La corrélation des variations spot/gaz vaut {spot_gas.loc['all', 'pearson']:.3f} sur "
                   f"{int(spot_gas.loc['all', 'pairs'])} mois appariés, contre {spot_gas.loc['2017_2020', 'pearson']:.3f} "
                   f"en 2017–2020 et {spot_gas.loc['2021_2022', 'pearson']:.3f} en 2021–2022. ")
    sections = [
        ("Périmètre et temporalité", "L'exploration détaillée s'arrête au 31 décembre 2024. Les fenêtres commencent à la date réelle de chaque produit. "
         "2025 est réservé à une évaluation ultérieure, sans garantie de protocole aveugle après les audits existants. "
         "Aucun modèle n'est ajusté et aucun score de test n'est publié. Les archives restent locales."),
        ("Demande électrique", " ".join(changes) + " Ces deux périmètres ne représentent pas la consommation réelle de Viteos. "
         f"Le calendrier exploratoire compte {summary['electricity']['days']} jours, dont "
         f"{summary['electricity']['dst_23_hour_days']} jours de 23 heures et {summary['electricity']['dst_25_hour_days']} de 25 heures. "
         "Les profils moyens utilisent énergie divisée par durée, et les énergies journalières ne sont pas normalisées artificiellement à 24 heures."),
        ("Saisonnalité et anomalies", season_text + " Les profils mois/jour/heure et les autocorrélations des niveaux et différences sont exportés avec leurs effectifs. "
         "Un score MAD conditionné par mois et jour de semaine utilise seulement 2015–2022 comme référence. "
         "Les signalements ne sont ni des erreurs certifiées ni des exclusions ; aucune valeur n'est supprimée ou imputée. "
         "Les limites des comparaisons entre années et la stationnarité restent ouvertes."),
        ("Associations météo", weather_text + "La température est la moyenne des relevés étiquetés pendant le jour civil, avec toutes les heures attendues. "
         "Les relations sont examinées en niveaux, différences quotidiennes et après centrage par année/mois/jour de semaine. "
         "Les corrélations sont descriptives, sans causalité ni performance prédictive démontrée. Les stations régionales ne mesurent pas une température nationale pondérée. "
         "La température réalisée du jour cible est interdite comme prédicteur disponible la veille."),
        ("Archives ENTSO-E", f"{forecast['pairs']} heures appariées. Écart défini comme prévu moins réalisé ; "
         f"MAE = {forecast['mae_mw']:.2f} MW, biais = {forecast['bias_mw']:.2f} MW et WAPE = {forecast['wape_pct']:.2f} %. "
         f"Seulement {forecast['known_before_delivery_pairs']} de ces prévisions ont été reçues localement avant leur livraison. "
         "Ce sont des écarts entre archives révisables, pas une validation des performances opérationnelles historiques."),
        ("Marchés et change", market_text + "Les prix spot quotidiens CH restent en EUR/MWh ; le gaz World Bank est un contexte mensuel USD/MMBtu, "
         "limité au régime de référence TTF à partir d'avril 2015. La maturité exacte du produit reste non qualifiée. "
         f"Les {summary['markets']['spot_nonpositive_days']} prix spot non positifs de la fenêtre restent présents ; les changements de prix sont absolus, "
         "sans rendement logarithmique pour le spot. Les corrélations des variations indiquent leurs effectifs et sous-périodes. "
         "Le premier changement à une rupture de méthode BNS est exclu. Une différence de monnaie ou de définition demeure attachée à chaque série. "
         "Aucune couverture de portefeuille ni VaR financière n'est inférée de ces diagnostics."),
        ("Gaz, flux et périmètres", "Le stockage UE est un niveau de fin de mois, sans ajout des pays membres à l'UE ni somme des stocks quotidiens. "
         "Les importations nettes de gaz suisses sont un flux mensuel national, pas une mesure de consommation finale. "
         "Les soldes électriques mensuels ne sont calculés que pour des mois quotidiens complets. Les anomalies de phase 02 restent suivies."),
        ("Prix de détail et mix déclaré", "Les prix moyens OFS restent séparés par profil et unité ; une année incomplète n'est pas présentée comme une moyenne annuelle complète. "
         "Les références OFEN utilisent uniquement la fréquence mensuelle pour éviter le double comptage. Le benchmark Pronovo est pondéré par volumes, "
         "avec couverture par indicateur, et inclut Viteos dans la référence nationale. Le mix déclaré n'est ni une production propre ni un volume de certificats détenu. "
         "Les GO 2025, hors fenêtre exploratoire, et les facteurs environnementaux ambigus ne sont pas réinterprétés."),
        ("Sources différées", "Les statistiques OFEN aux unités non qualifiées, les dates d'effet tarifaires, la production OFEN au statut ambigu, "
         "l'historique insuffisant des runs Open-Meteo et les prix A44 restent sous réserve. Aucune nouvelle analyse ou diffusion Investing. "
         "Les pages documentaires sont inventoriées, sans index partagé ni prétention de conformité réglementaire."),
        ("Préparation de phase 04", "Apprentissage proposé : 2015–2022 ; validation à origines successives : 2023–2024 ; test : 2025 ; suivi : 2026 partiel. "
         "Séparer les cibles nationale et cantonale, ajuster transformations et hyperparamètres sur apprentissage/validation uniquement, et geler le test. "
         "Baselines à évaluer en phase 04 : persistance du dernier jour disponible et même jour de semaine précédent, en puissance moyenne multipliée par la durée du jour cible. "
         "Mesurer MAE, RMSE, biais (prévu − réalisé) en MWh et WAPE énergétique, avec dénominateur nul laissé indéfini. "
         "Les jours calendaires doivent être alignés ; une lacune ne devient pas un retard d'une ligne arbitraire. "
         "Les variables réalisées du jour cible et les publications mensuelles non encore disponibles sont exclues d'un modèle opérationnel. "
         "Les expériences historiques devront être étiquetées rétrospectives tant que les disponibilités ne sont pas prouvées."),
    ]
    text = "# Phase 03 — Résultats exploratoires locaux\n\n"
    for title, body in sections:
        text += f"## {title}\n\n{body}\n\n"
    text += "## Tables et figures\n\nVoir `tables/`, `figures/`, `summary.json` et les empreintes dans `manifest.json`. "
    text += "Les huit modules et les 69 exigences restent le périmètre du projet. Aucun passage automatique en phase 04.\n"
    (out.path / "report.md").write_text(text)
    style = "body{font:16px/1.6 system-ui,sans-serif;max-width:1120px;margin:32px auto;padding:0 24px;color:#18323c;background:#fafcfd}h1,h2{color:#145773}section{margin:28px 0}img{width:100%;height:auto;background:white;border:1px solid #d5e0e5}table{border-collapse:collapse;font-size:13px;width:100%}td,th{border:1px solid #d5e0e5;padding:6px;text-align:left}nav a{margin-right:18px}a{color:#145773}footer{padding:24px 0;border-top:1px solid #d5e0e5}"
    html = f'<!doctype html><html lang="fr"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>EnergySupply AI — Phase 03</title><style>{style}</style><body>'
    html += '<h1>EnergySupply AI — Analyse exploratoire</h1><p>2015–2024 · résultats locaux · aucune donnée de portefeuille réel</p>'
    html += '<nav><a href="#findings">Constats</a><a href="#figures">Figures</a><a href="#sources">Sources</a><a href="report.md">Rapport Markdown</a></nav><main id="findings">'
    for title, body in sections:
        html += f"<section><h2>{escape(title)}</h2><p>{escape(body)}</p></section>"
    html += '<section><h2>Corrélations avec la demande NE</h2>' + weather_ne.to_html(index=False, float_format=lambda x: f"{x:.3f}") + '</section>'
    html += '<section id="figures"><h2>Figures exportables</h2>'
    for path in sorted((out.path / "figures").glob("*.png")):
        label = path.stem.replace("_", " ")
        html += f'<figure><img loading="lazy" src="figures/{path.name}" alt="{escape(label)}"><figcaption>{escape(label)} — <a href="figures/{path.with_suffix(".svg").name}">SVG</a></figcaption></figure>'
    html += '</section><section id="sources"><h2>Éligibilité par source</h2>' + scope.to_html(index=False) + '</section>'
    html += '<section><h2>Tables locales</h2><ul>'
    for name in sorted(out.tables):
        html += f'<li><a href="tables/{name}.csv">{escape(name)}</a> ({out.tables[name]["rows"]} lignes)</li>'
    html += '</ul></section></main><footer>Sources : Swissgrid, ENTSO-E, OFEN, MétéoSuisse, World Bank, BNS, OFS, Pronovo et documents publics référencés dans le catalogue. Usage local et réserves de phase 02 maintenues. Les CSV, figures et ce rapport restent locaux.</footer></body></html>'
    (out.path / "index.html").write_text(html)
