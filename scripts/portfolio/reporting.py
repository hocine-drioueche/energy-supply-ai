"""Rapport de scénarios fictifs : risques de budget, coûts absolus et limites."""
from html import escape

import numpy as np
import pandas as pd

from scripts.analysis.figures import plt,save
from scripts.portfolio.protocol import PROTOCOL,STRATEGIES


def read(out,name):
    return pd.read_csv(out.path/"tables"/f"{name}.csv")


def generate_report(out,summary):
    names=list(STRATEGIES)
    positions=read(out,"portfolio_monthly_positions")
    budgets=read(out,"budget_summary")
    risk=read(out,"budget_risk_metrics")
    fig,axes=plt.subplots(2,1,figsize=(11,7),sharex=True)
    for name in names:
        group=positions.loc[positions.strategy.eq(name)]
        dates=pd.to_datetime(group.month)
        axes[0].plot(dates,100*group.coverage_ratio,marker="o",label=name)
        axes[1].plot(dates,group.open_mwh,marker="o",label=name)
    axes[0].axhline(100,color="#748591",linestyle="--")
    axes[1].axhline(0,color="#748591")
    axes[0].set(ylabel="Couverture brute (%)",title="Contrats fictifs : couverture non plafonnée")
    axes[1].set(ylabel="Position ouverte (MWh)",title="Positive = achat résiduel ; négative = revente")
    axes[0].legend(fontsize=8,ncol=2)
    save(out,"01_coverage_and_positions",fig)

    fig,ax=plt.subplots(figsize=(9,5))
    annual=risk.loc[risk.horizon_days.eq(365)&risk.level.eq(.99)]
    for row in annual.itertuples():
        ax.scatter(row.expected_cost_chf/1000,row.es_total_cost_chf/1000,s=65)
        ax.annotate(row.strategy,(row.expected_cost_chf/1000,row.es_total_cost_chf/1000),xytext=(5,5),textcoords="offset points",fontsize=9)
    ax.set(title="Coût moyen et queue de coût absolu · aucune sélection automatique",
           xlabel="Coût nominal moyen simulé (milliers CHF)",ylabel="ES 99 % du coût total (milliers CHF)")
    save(out,"02_cost_tail_tradeoffs",fig)

    fig,axes=plt.subplots(1,3,figsize=(14,4))
    for ax,horizon in zip(axes,PROTOCOL["horizons"]):
        group=risk.loc[risk.horizon_days.eq(horizon)&risk.level.eq(.99)].set_index("strategy").loc[names]
        ax.bar(range(len(names)),group.var_chf/1000,label="VaR 99 %",alpha=.7)
        ax.plot(range(len(names)),group.es_chf/1000,"o",color="#c47021",label="ES 99 %")
        ax.set(title=f"{horizon} jours dès le 01.01.2025",ylabel="Dépassement de budget (milliers CHF)",xticks=range(len(names)),xticklabels=names)
        plt.setp(ax.get_xticklabels(),rotation=35,ha="right",fontsize=8)
        ax.legend(fontsize=8)
    fig.suptitle("Scénarios de trésorerie fictifs · pas de VaR de marché réglementaire")
    save(out,"03_budget_var_es_horizons",fig)

    attribution=read(out,"es_factor_attribution")
    group=attribution.loc[attribution.horizon_days.eq(365)&attribution.level.eq(.99)]
    fig,ax=plt.subplots(figsize=(10,5))
    positive,negative=np.zeros(len(names)),np.zeros(len(names))
    for factor in ("price","volume","fx"):
        values=group.loc[group.factor.eq(factor)].set_index("strategy").loc[names,"es_contribution_chf"].to_numpy()/1000
        ax.bar(names,values,bottom=np.where(values>=0,positive,negative),label=factor)
        positive+=np.where(values>=0,values,0)
        negative+=np.where(values<0,values,0)
    ax.axhline(0,color="#748591")
    ax.set(title="Contributions de Shapley à l’ES 99 % annuelle · signes conservés",
           ylabel="Milliers CHF · somme = ES du dépassement de budget")
    ax.legend()
    save(out,"04_signed_es_contributions",fig)

    stress=read(out,"deterministic_stresses")
    matrix=stress.loc[stress.horizon_days.eq(365)].pivot(index="stress",columns="strategy",values="budget_deviation_chf")/1000
    fig,ax=plt.subplots(figsize=(10,6))
    bound=max(abs(matrix.min().min()),abs(matrix.max().max()))
    im=ax.imshow(matrix,vmin=-bound,vmax=bound,cmap="RdBu_r",aspect="auto")
    ax.set(xticks=range(len(matrix.columns)),yticks=range(len(matrix)),xticklabels=matrix.columns,yticklabels=matrix.index,
           title="Stress déterministes · aucun niveau de probabilité attribué")
    plt.setp(ax.get_xticklabels(),rotation=25,ha="right",fontsize=8)
    for i in range(len(matrix)):
        for j in range(len(matrix.columns)):
            value=matrix.iloc[i,j]
            ax.text(j,i,f"{value:.0f}",ha="center",va="center",color="white" if abs(value)>.6*bound else "black")
    ax.grid(False)
    fig.colorbar(im,ax=ax,label="Écart au budget (milliers CHF)")
    save(out,"05_deterministic_stresses",fig)

    convergence=read(out,"monte_carlo_convergence")
    fig,ax=plt.subplots(figsize=(10,5))
    for name in names:
        group=convergence.loc[convergence.strategy.eq(name)&convergence.horizon_days.eq(365)&convergence.level.eq(.99)]
        ax.plot(group.samples,group.es_chf/1000,marker="o",label=name)
    ax.set(title="ES 99 % annuelle : sensibilité au nombre de scénarios imbriqués",
           xlabel="Nombre de scénarios",ylabel="ES du dépassement (milliers CHF)")
    ax.legend(fontsize=8)
    save(out,"06_monte_carlo_convergence",fig)

    robustness=read(out,"risk_assumption_sensitivity")
    group=robustness.loc[robustness.strategy.eq("balanced")&robustness.level.eq(.99)]
    fig,ax=plt.subplots(figsize=(11,4))
    ax.bar(group.setting,group.es_chf/1000,color="#176b87")
    ax.set(title="Portefeuille balanced : sensibilité aux hypothèses · 3 000 scénarios par cas",
           ylabel="ES 99 % annuelle (milliers CHF)")
    plt.setp(ax.get_xticklabels(),rotation=25,ha="right")
    save(out,"07_assumption_sensitivity",fig)

    replay=read(out,"historical_index_replay")
    fig,ax=plt.subplots(figsize=(11,5))
    for name,group in replay.groupby("strategy",sort=False):
        ax.plot(pd.to_datetime(group.date),group.budget_deviation_chf.cumsum()/1000,label=name)
    ax.set(title="Rejeu 2025 : indices historiques et demande fictive · pas une validation des probabilités",
           ylabel="Écart cumulé au budget (milliers CHF)")
    ax.legend(fontsize=8)
    save(out,"08_historical_index_replay",fig)

    display=annual[["strategy","budget_chf","expected_cost_chf","var_chf","es_chf","es_total_cost_chf"]]
    sections=[
        ("Nature du portefeuille","Volumes, contrats, prix fixes et couvertures sont entièrement fictifs. La demande synthétique n’est ni une clientèle Viteos ni une consommation cantonale rebaptisée. "
         "Les indices publics de marché conservent leur périmètre et sont distingués des hypothèses de contrats. Aucune transaction ou nomination n’est exécutée."),
        ("Comptabilité et signes","Position ouverte = demande − livraison fixe ; positive = courte, négative = longue. Une revente à prix négatif est une charge. "
         "Le coût fixe pondéré est rapporté aux volumes contractuels ; le coût net par MWh consommé inclut les règlements résiduels et reste distinct. "
         "La couverture brute n’est pas plafonnée à 100 % et les positions sont valorisées par jour avant agrégation."),
        ("Mesure de risque","Perte = coût nominal scénario − budget propre de la stratégie. VaR : quantile empirique ; ES/CVaR : moyenne exacte de la masse de queue, "
         "avec partage fractionnaire des observations au quantile et gains négatifs conservés. Les coûts absolus et une référence commune complètent les dépassements de budget. "
         "Ce n’est ni une valeur de marché de contrats négociés ni une mesure réglementaire de capital."),
        ("Scénarios","10 000 scénarios, graine fixe, blocs de 14 jours sur prix/change joints 2017–2024, conditionnés sur mois/jour de semaine. "
         "Le prix s’écarte d’une courbe budgétaire fictive par résidu additif, sans logarithme du prix ni suppression des valeurs négatives. "
         "Le change reste positif par composition des innovations logarithmiques ; les jours sans publication cible ne créent pas un fixing futur. "
         "Volume : facteur lognormal fictif, persistance et coefficient latent prix/volume supposés, sans transfert des intervalles de phase 04."),
        ("Stratégies et change","Les quatre stratégies utilisent les mêmes scénarios. La couverture de change est un règlement fictif sur les dépenses EUR fixes : "
         "un gain lorsque CHF/EUR augmente compense une partie de l’achat de devises. Elle ne couvre pas automatiquement les positions résiduelles et ne constitue pas un forward de marché observé. "
         "Le coût de la couverture physique est visible dans les coûts totaux ; aucune stratégie gagnante n’est choisie automatiquement."),
        ("Contributions","Les interactions prix/volume/change sont réparties exactement entre trois contributions de Shapley. Leur somme égale l’écart de coût par scénario. "
         "Les contributions à l’ES utilisent les mêmes poids de queue que le portefeuille ; elles peuvent être négatives. Les VaR isolées ne sont pas additionnées."),
        ("Robustesse","Neuf stress sans probabilités, blocs 7/14/28 jours, dépendance latente 0/0,35/0,7 et volume nominal 10/20 %. "
         "Les convergences par préfixes de scénarios illustrent l’erreur Monte-Carlo conditionnelle ; elles ne certifient pas les probabilités réelles ni les régimes futurs. "
         "Une seule trajectoire d’indices 2025 avec demande fictive est rejouée : ce n’est pas une validation fréquentiste de la VaR."),
        ("Limites","Disponibilité historique non prouvée, pas de courbe forward ni de base horaire, financement, appels de marge, taxes, coûts réseau, spreads, liquidité ou probabilités de défaut calibrées. "
         "Le stress de rupture conserve les paiements fixes (take-or-pay fictif), sans récupération. Le gaz et les prix Investing/A44 restent non qualifiés. "
         "Les données, dérivés et modèles restent locaux, et toute hypothèse peut modifier les résultats ; aucune recommandation d’achat réelle."),
    ]
    markdown="# Phase 05 — Portefeuille et risques entièrement simulés\n\n"
    for title,body in sections:markdown+=f"## {title}\n\n{body}\n\n"
    markdown+="## Références de méthode\n\nDéfinition par masse de queue : [Acerbi et Tasche](https://arxiv.org/abs/cond-mat/0105191). "
    markdown+="Produits spot/futures : [OFEN](https://energiedashboard.admin.ch/preise/strom). La convention de date de règlement de cette simulation n’attribue pas une date native de livraison au CSV.\n\n"
    markdown+="## Exports\n\nClasseur `simulated_portfolio_risk.xlsx`, tables CSV, figures PNG/SVG, hypothèses et empreintes locales. Dates ZIP/Excel normalisées pour le rejeu ; date réelle de livraison dans le manifeste.\n"
    (out.path/"report.md").write_text(markdown)
    style="body{font:16px/1.6 system-ui,sans-serif;max-width:1180px;margin:32px auto;padding:0 24px;color:#18323c;background:#fafcfd}h1,h2{color:#145773}img{width:100%;height:auto;background:white;border:1px solid #d5e0e5}table{border-collapse:collapse;font-size:13px;width:100%}td,th{border:1px solid #d5e0e5;padding:6px;text-align:left}a{color:#145773}section{margin:28px 0}.scroll{overflow-x:auto}"
    html=f'<!doctype html><html lang="fr"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>EnergySupply AI — Phase 05 simulée</title><style>{style}</style><body>'
    html+='<h1>Portefeuille et risques simulés</h1><p>Contrats fictifs · budget nominal CHF · aucune transaction réelle</p>'
    html+='<h2>Risque annuel à 99 % sous hypothèses</h2><div class="scroll">'+display.to_html(index=False,float_format=lambda x:f"{x:,.2f}")+'</div>'
    for title,body in sections:html+=f'<section><h2>{escape(title)}</h2><p>{escape(body)}</p></section>'
    html+='<p>Références : <a href="https://arxiv.org/abs/cond-mat/0105191">Acerbi et Tasche, ES</a> ; <a href="https://energiedashboard.admin.ch/preise/strom">OFEN, spot/futures</a>.</p>'
    html+='<p><a href="simulated_portfolio_risk.xlsx">Classeur Excel local</a> · <a href="report.md">Rapport Markdown</a> · <a href="protocol.json">Hypothèses</a></p>'
    for path in sorted((out.path/"figures").glob("*.png")):
        label=path.stem.replace("_"," ")
        html+=f'<figure><img loading="lazy" src="figures/{path.name}" alt="{escape(label)}"><figcaption>{escape(label)} — <a href="figures/{path.with_suffix(".svg").name}">SVG</a></figcaption></figure>'
    html+='<h2>Tables locales</h2><ul>'
    for name in sorted(out.tables):html+=f'<li><a href="tables/{name}.csv">{escape(name)}</a> ({out.tables[name]["rows"]} lignes)</li>'
    html+='</ul><footer>Sources publiques : OFEN et BCE pour les seuls indices historiques. Les volumes, contrats et stratégies restent fictifs ; les périmètres ne sont pas confondus. Phase 06 non engagée.</footer></body></html>'
    (out.path/"index.html").write_text(html)
