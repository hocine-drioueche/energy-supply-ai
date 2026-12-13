"""Rapport local, graphiques et réserves des expériences de prévision."""
from html import escape

import numpy as np
import pandas as pd

from scripts.analysis.figures import plt,save
from scripts.forecasting.protocol import HORIZONS,LEVELS


def read(out,name):
    return pd.read_csv(out.path/"tables"/f"{name}.csv")


def generate_report(out,summary):
    selection=read(out,"selection_metrics")
    test=read(out,"test_metrics")
    predictions=read(out,"test_predictions")
    choices=summary["selected"]
    selected_rows=[]
    for choice in choices:
        target,horizon,recipe=choice["target"],choice["horizon"],choice["selected_recipe"]
        row=test.loc[test.target.eq(target)&test.horizon.eq(horizon)&test.recipe.eq(recipe)].iloc[0].to_dict()
        base=test.loc[test.target.eq(target)&test.horizon.eq(horizon)&test.recipe.eq("seasonal_week")].iloc[0]
        row["gain_vs_weekly_mae_pct"]=100*(1-row["mae_mwh"]/base.mae_mwh) if base.mae_mwh else np.nan
        selected_rows.append(row)
    selected=pd.DataFrame(selected_rows)
    out.table("selected_test_summary",selected)
    fig,axes=plt.subplots(1,2,figsize=(13,5))
    for ax,target,label in [(axes[0],"ne","Canton NE"),(axes[1],"ch","Finale bloc CH")]:
        data=selection.loc[selection.target.eq(target)&selection.horizon.eq(1)].sort_values("mae_mwh")
        colors=["#8d9ba4" if r in ("persistence","seasonal_week") else "#176b87" for r in data.recipe]
        ax.barh(data.recipe,data.mae_mwh,color=colors)
        ax.invert_yaxis()
        ax.set(title=label,xlabel="MAE de sélection (MWh/jour)")
    fig.suptitle("Sélection J+1 · origines croissantes · test et calibrage exclus")
    save(out,"01_selection_mae",fig)

    fig,axes=plt.subplots(2,1,figsize=(12,7),sharex=True)
    for ax,target,label in [(axes[0],"ne","Canton NE"),(axes[1],"ch","Finale bloc CH")]:
        choice=next(c for c in choices if c["target"]==target and c["horizon"]==1)
        group=predictions.loc[predictions.target.eq(target)&predictions.horizon.eq(1)&predictions.recipe.eq(choice["selected_recipe"])].copy()
        dates=pd.to_datetime(group.delivery_date)
        ax.fill_between(dates,group.lower_90_mwh,group.upper_90_mwh,color="#97c7d8",alpha=.5,label="Intervalle 90 % nominal")
        ax.plot(dates,group.actual_mwh,color="#253b45",linewidth=.8,label="Réalisé rétrospectif")
        ax.plot(dates,group.predicted_mwh,color="#c47021",linewidth=.8,label=choice["selected_recipe"])
        ax.set(title=label,ylabel="MWh/jour")
        ax.legend(fontsize=8,loc="upper right")
    fig.suptitle("Test 2025 · paramètres et intervalles gelés · test non totalement aveugle")
    save(out,"02_test_predictions",fig)

    fig,axes=plt.subplots(1,2,figsize=(12,4))
    for ax,target,label in [(axes[0],"ne","Canton NE"),(axes[1],"ch","Finale bloc CH")]:
        group=selected.loc[selected.target.eq(target)]
        ax.plot(group.horizon,group.mae_mwh,marker="o",label="Recette sélectionnée")
        weekly=test.loc[test.target.eq(target)&test.recipe.eq("seasonal_week")]
        naive=test.loc[test.target.eq(target)&test.recipe.eq("persistence")]
        ax.plot(weekly.horizon,weekly.mae_mwh,marker="o",label="Référence hebdomadaire")
        ax.plot(naive.horizon,naive.mae_mwh,marker="o",label="Persistance")
        ax.set(title=label,xlabel="Horizon en jours civils",ylabel="MAE test (MWh/jour)",xticks=list(HORIZONS))
        ax.legend(fontsize=8)
    save(out,"03_test_horizon_comparison",fig)

    fig,axes=plt.subplots(1,2,figsize=(11,4),sharey=True)
    for ax,target,label in [(axes[0],"ne","Canton NE"),(axes[1],"ch","Finale bloc CH")]:
        ax.plot([.75,1],[.75,1],"--",color="#748591",label="Nominal")
        for row in selected.loc[selected.target.eq(target)].itertuples():
            values=[getattr(row,f"empirical_coverage_{int(round(100*level))}") for level in LEVELS]
            ax.plot(LEVELS,values,marker="o",label=f"H={row.horizon}")
        ax.set(title=label,xlabel="Niveau nominal",ylabel="Couverture empirique test",ylim=(0,1.02))
        ax.legend(fontsize=8)
    fig.suptitle("Intervalles temporels · couverture empirique, sans garantie d'échangeabilité")
    save(out,"04_interval_coverage",fig)

    watches=read(out,"monitor_rolling_watch")
    fig,axes=plt.subplots(2,1,figsize=(11,6),sharex=True)
    for ax,target,label in [(axes[0],"ne","Canton NE"),(axes[1],"ch","Finale bloc CH")]:
        group=watches.loc[watches.target.eq(target)&watches.horizon.eq(1)]
        ax.plot(pd.to_datetime(group.delivery_date),group.relative_mae,label="MAE sélectionné / MAE hebdomadaire")
        ax.axhline(1.1,color="#c47021",linestyle="--",label="Seuil descriptif 1,10")
        ax.set(title=label,ylabel="Ratio sur 28 jours")
        ax.legend(fontsize=8)
    fig.suptitle("Surveillance 2026 partiel · modèle gelé · aucune action automatique")
    save(out,"05_monitoring_error_ratio",fig)

    ablation=[]
    for target in ("ne","ch"):
        for horizon in HORIZONS:
            for kind,base,weather in [("Ridge","ridge_load","ridge_weather"),("LightGBM","lgb_load","lgb_weather")]:
                group=selection.loc[selection.target.eq(target)&selection.horizon.eq(horizon)].set_index("recipe")
                ablation.append(dict(target=target,horizon=horizon,family=kind,
                                     load_mae_mwh=group.loc[base,"mae_mwh"],weather_mae_mwh=group.loc[weather,"mae_mwh"],
                                     weather_gain_pct=100*(1-group.loc[weather,"mae_mwh"]/group.loc[base,"mae_mwh"])))
    ablation=pd.DataFrame(ablation)
    out.table("weather_selection_ablation",ablation)
    fig,axes=plt.subplots(1,2,figsize=(11,4),sharey=True)
    for ax,target,label in [(axes[0],"ne","Canton NE"),(axes[1],"ch","Finale bloc CH")]:
        for family in ("Ridge","LightGBM"):
            group=ablation.loc[ablation.target.eq(target)&ablation.family.eq(family)]
            ax.plot(group.horizon,group.weather_gain_pct,marker="o",label=family)
        ax.axhline(0,color="#748591")
        ax.set(title=label,xlabel="Horizon",ylabel="Gain MAE de météo passée (%)",xticks=list(HORIZONS))
        ax.legend()
    fig.suptitle("Ablation sur sélection seulement · pas de météo réalisée du jour cible")
    save(out,"06_weather_ablation",fig)

    drift=read(out,"monitor_feature_drift")
    fig,axes=plt.subplots(1,2,figsize=(12,4),sharey=True)
    for ax,target,label in [(axes[0],"ne","Canton NE"),(axes[1],"ch","Finale bloc CH")]:
        for feature,group in drift.loc[drift.target.eq(target)&drift.horizon.eq(1)].groupby("feature"):
            ax.plot(pd.to_datetime(group.month),group.psi,marker="o",label=feature)
        ax.axhline(.25,color="#c47021",linestyle="--",label="Seuil descriptif 0,25")
        ax.set(title=label,ylabel="PSI : référence du même mois civil")
        ax.legend(fontsize=8)
    save(out,"07_feature_drift",fig)

    descriptors=read(out,"selected_model_descriptors")
    fig,axes=plt.subplots(1,2,figsize=(13,5))
    for ax,target,label in [(axes[0],"ne","Canton NE"),(axes[1],"ch","Finale bloc CH")]:
        group=descriptors.loc[descriptors.target.eq(target)&descriptors.horizon.eq(1)].copy()
        group["magnitude"]=group.value.abs()
        group=group.nlargest(8,"magnitude").sort_values("magnitude")
        ax.barh(group.feature,group.value,color="#176b87")
        ax.set(title=label,xlabel="Coefficient standardisé ou gain interne selon modèle")
    fig.suptitle("Descripteurs des modèles gelés · associations, pas effets causaux")
    save(out,"08_model_descriptors",fig)

    columns=["target","horizon","recipe","samples","mae_mwh","rmse_mwh","bias_mwh","wape_pct",
             "gain_vs_weekly_mae_pct","empirical_coverage_90","mean_width_mwh_90"]
    display=selected[columns]
    sections=[
        ("Protocole", "Deux cibles distinctes : consommation cantonale NE et consommation finale du bloc suisse CH, jamais le portefeuille réel de Viteos. "
         "H=1/2/7 jours civils, décision à minuit Europe/Zurich H jours avant la livraison. Seules les journées terminées alimentent les caractéristiques. "
         "Le modèle prédit des MW moyens puis multiplie par les 23/24/25 heures du jour cible."),
        ("Sélection et gel", "Sept recettes fixées avant les scores : persistance, référence hebdomadaire, Ridge, LightGBM, avec/sans météo passée. "
         "Sélection sur MAE énergétique, origines trimestrielles croissantes de 2023 à juin 2024. Les frontières sont purgées par horizon. "
         "Chaque modèle choisi est ajusté avant juillet 2024 puis gelé pendant le calibrage et les évaluations 2025/2026. Aucune sélection ou correction du choix sur le test."),
        ("Intervalles", "Calibrage juillet–décembre 2024, fin purgée pour que chaque résidu soit connu avant la première décision du test. "
         "Quantile fini d'erreur absolue de puissance, niveaux 80/90/95 %, reconversion en énergie selon durée cible. "
         "La dépendance temporelle interdit de revendiquer une garantie universelle de couverture ; couverture, largeur et score d'intervalle sont mesurés."),
        ("Interprétation du test", "2025 était réservé à l'évaluation mais déjà exposé aux audits descriptifs. Le test n'est donc pas entièrement aveugle. "
         "Les observations passées de 2025 servent de retards aux décisions ultérieures ; aucune observation du jour cible ni ajustement des paramètres ne sert à le prévoir. "
         "Un gain négatif face à la référence hebdomadaire est conservé et ne provoque aucun changement rétroactif de recette."),
        ("Météo et absences", "Les trois stations apportent seulement leur température passée et ses moyennes retardées. Les absences météo sont remplacées "
         "par une médiane apprise sur entraînement, avec indicateurs d'absence. Les cibles et retards de charge manquants ne sont pas imputés. "
         "L'historique de runs est insuffisant pour tester la météo future reçue la veille ; aucun résultat n'en revendique le bénéfice."),
        ("Surveillance", "En 2026 partiel, diagnostics sur 28 jours : MAE relative à l'hebdomadaire, biais et couverture. PSI par mois civil comparé aux observations "
         "d'entraînement du même mois. Seuils descriptifs définis avant les résultats ; fenêtres chevauchantes, pas de garantie de faux positifs séquentiels. "
         "Aucune action de portefeuille, nomination ou réentraînement de production n'est déclenché."),
        ("Réentraînement contrôlé", "Six candidats séparés utilisent la même recette choisie, un apprentissage antérieur à mai 2026 et un calibrage mai–octobre 2026. "
         "Ils ne remplacent pas le modèle évalué. Aucune observation postérieure à leur calibrage n'est disponible pour mesurer leurs performances futures. "
         "Promotion bloquée, versions et dates conservées ; une validation future et l'accord du propriétaire sont nécessaires."),
        ("Limites d'usage", "La disponibilité historique des sources n'est pas prouvée. Tous les scores sont ceux d'une recherche rétrospective, pas d'un service de prévision en exploitation. "
         "Le mode opérationnel de l'inférence refuse les données non prouvées ou le modèle non promu ; les demandes sans historique récent sont également refusées. "
         "FOR-02 reste conditionnel : importations nettes de gaz ≠ consommation finale. Pas de prix A44, cotations Investing ou publications contemporaines non disponibles comme prédicteurs."),
    ]
    markdown="# Phase 04 — Modélisation rétrospective locale\n\n"
    for title,body in sections:
        markdown+=f"## {title}\n\n{body}\n\n"
    markdown+="## Résultats\n\nVoir `tables/selected_test_summary.csv`, les scores détaillés, les figures, `registry.json`, `protocol.json` et les empreintes dans `manifest.json`.\n"
    (out.path/"report.md").write_text(markdown)
    style="body{font:16px/1.6 system-ui,sans-serif;max-width:1180px;margin:32px auto;padding:0 24px;color:#18323c;background:#fafcfd}h1,h2{color:#145773}img{width:100%;height:auto;background:white;border:1px solid #d5e0e5}table{border-collapse:collapse;font-size:12px;width:100%}td,th{border:1px solid #d5e0e5;padding:6px;text-align:left}.scroll{overflow-x:auto}a{color:#145773}section{margin:28px 0}"
    html=f'<!doctype html><html lang="fr"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>EnergySupply AI — Phase 04</title><style>{style}</style><body>'
    html+='<h1>Phase 04 — Modélisation rétrospective</h1><p>Modèles et intervalles gelés · aucun portefeuille réel · sorties locales</p>'
    html+='<h2>Test 2025 des recettes choisies</h2><div class="scroll">'+display.to_html(index=False,float_format=lambda x:f"{x:.3f}")+'</div>'
    for title,body in sections:
        html+=f'<section><h2>{escape(title)}</h2><p>{escape(body)}</p></section>'
    html+='<h2>Figures exportables</h2>'
    for path in sorted((out.path/"figures").glob("*.png")):
        label=path.stem.replace("_"," ")
        html+=f'<figure><img loading="lazy" src="figures/{path.name}" alt="{escape(label)}"><figcaption>{escape(label)} — <a href="figures/{path.with_suffix(".svg").name}">SVG</a></figcaption></figure>'
    html+='<h2>Tables locales</h2><ul>'
    for name in sorted(out.tables):
        html+=f'<li><a href="tables/{name}.csv">{escape(name)}</a> ({out.tables[name]["rows"]} lignes)</li>'
    html+='</ul><p><a href="report.md">Rapport Markdown</a> · <a href="registry.json">Versions de modèles</a> · <a href="protocol.json">Protocole</a></p>'
    html+='<footer>Sources : Swissgrid et MétéoSuisse, versions locales référencées dans le catalogue. Réserves de disponibilité et de droits maintenues. Phase 05 non engagée.</footer></body></html>'
    (out.path/"index.html").write_text(html)
