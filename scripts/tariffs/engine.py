"""Calcul décimal, périmètres explicites et refus des entrées non qualifiées."""
from decimal import Decimal, ROUND_HALF_UP

import pandas as pd

from scripts.tariffs.sources import ELECTRIC

CENT=Decimal("0.01")
ALLOWED_LOCATION="Neuchatel_city_excluding_Valangin_Corcelles_Cormondreche"


def decimal(value, *, nonnegative=True):
    result=Decimal(str(value))
    if not result.is_finite() or (nonnegative and result<0):raise ValueError("Quantité non finie ou négative")
    return result


def money(value):
    return decimal(value).quantize(CENT,rounding=ROUND_HALF_UP)


def line_cost(row, quantity, *, invoice_id, quantity_unit):
    quantity=decimal(quantity)
    divisor=100 if row["unit"].startswith("ct/") else 1
    unit_price=decimal(row["rate_ht"])/divisor
    tax=decimal(row["vat_rate"])
    exact_net=quantity*unit_price
    net=money(exact_net)
    # VAT is computed on the rounded HT line, then rounded to a centime.
    vat=money(net*tax)
    return dict(invoice_id=invoice_id,document_id=row["document_id"],page=int(row["page"]),
        source_line=int(row["line_start"]),sha256=row["sha256"],component=row["component"],period=row["period"],
        quantity=str(quantity),quantity_unit=quantity_unit,unit_price_chf=str(unit_price),vat_rate=str(tax),
        exact_ht_chf=str(exact_net),ht_chf=str(net),vat_chf=str(vat),ttc_chf=str(net+vat),is_simulated=True)


def electric_bill(components, year, mode, quantities, *, fuse_a, location, invoice_id,
                  double_meter_ready, product="base"):
    if mode not in ("simple","double"):raise ValueError("Profil inconnu")
    if year not in ELECTRIC:raise ValueError("Année électrique non qualifiée")
    if location!=ALLOWED_LOCATION:raise ValueError("Taxes communales non qualifiées pour ce territoire")
    if product!="base":raise ValueError("Plus-value produit à qualifier séparément")
    if mode=="double" and double_meter_ready is not True:raise ValueError("Comptage double non qualifié")
    expected={"ALL"} if mode=="simple" else {"HP","HC"}
    if set(quantities)!=expected:raise ValueError("Périodes de consommation incomplètes")
    total=sum(map(decimal,quantities.values()),Decimal(0))
    if year<2025 and decimal(fuse_a)>=40:raise ValueError("B1 exige des fusibles inférieurs à 40 A")
    if year>=2025 and total>=50000:raise ValueError("PC exige moins de 50 000 kWh/an")
    profile=(f"B1_{mode}" if year<2025 else f"PC_{mode}" if year==2025 else "PCS" if mode=="simple" else "PCD")
    rows=components.loc[components.document_id.eq(ELECTRIC[year]) & components.profile.eq(profile)]
    if rows.empty:raise ValueError("Barème absent")
    lines=[]
    for row in rows.to_dict("records"):
        if row["component"]=="printed_total":continue
        if row["unit"]=="CHF/month":quantity=12; unit="month"
        elif row["unit"]=="ct/kWh":quantity=total if row["period"]=="ALL" else decimal(quantities[row["period"]]); unit="kWh"
        else:raise ValueError("Composante hors périmètre de facture")
        lines.append(line_cost(row,quantity,invoice_id=invoice_id,quantity_unit=unit))
    return lines


def gas_documents(components, year):
    result=components.loc[components.year.eq(year) & components.profile.eq("TGN1") & components.component.eq("co2_tax")]
    docs=sorted(set(result.document_id))
    if not docs:raise ValueError("Année gaz non qualifiée")
    if year==2026:
        left=components.loc[components.document_id.eq("Tarifs-gaz_2026")]
        right=components.loc[components.document_id.eq("Tarifs-gaz_2026_vNovembre")]
        cols=["profile","component","period","unit","rate_ht","vat_rate"]
        if not left[cols].reset_index(drop=True).equals(right[cols].reset_index(drop=True)):
            raise ValueError("Révisions de même date d’effet avec prix divergents : choix humain requis")
        docs=["Tarifs-gaz_2026"] # Not a fictitious November price break; both editions stay in registry.
    return docs


def gas_bill(components, year, tier, monthly_kwh, *, reference_kwh, reference_basis,
             bio10, invoice_id, allow_historical_biogas_assumption=False):
    limits={"TGN1":(0,50000),"TGN2":(50001,500000),"TGN3":(500001,5000000)}
    if tier not in limits:raise ValueError("Catégorie gaz non qualifiée")
    low,high=limits[tier]
    if not low<=decimal(reference_kwh)<=high:raise ValueError("Volume de référence hors catégorie fournie")
    if reference_basis!=("previous_October_September" if year==2027 else "explicit_simulated_annual_reference"):
        raise ValueError("Période de référence de catégorie non qualifiée")
    if set(monthly_kwh)!=set(range(1,13)):raise ValueError("Douze consommations mensuelles explicites requises")
    quantities={month:decimal(q) for month,q in monthly_kwh.items()}
    if not isinstance(bio10,bool):raise ValueError("Option biogaz explicite requise")
    if bio10 and year<2026 and not allow_historical_biogas_assumption:
        raise ValueError("Assiette historique du supplément à confirmer ; hypothèse explicite requise")
    lines=[]
    for document in gas_documents(components,year):
        months=range(1,10) if year==2023 and "octobre" not in document else range(10,13) if year==2023 else range(1,13)
        energy=sum((quantities[m] for m in months),Decimal(0))
        rows=components.loc[components.document_id.eq(document) & components.profile.eq(tier)]
        for row in rows.to_dict("records"):
            component=row["component"]
            if component=="biogas_premium" and not bio10:continue
            quantity=Decimal(len(months)) if component=="fixed_energy" else energy
            if component=="co2_tax" and bio10:quantity*=Decimal("0.9")
            line=line_cost(row,quantity,invoice_id=invoice_id,quantity_unit="month" if component=="fixed_energy" else "kWh")
            line.update(months=",".join(map(str,months)),biogas_assiette_assumed=bool(bio10 and year<2026))
            lines.append(line)
    return lines


def feed_in_credit(components, year, *, technology, capacity_kva, injection_kwh,
                   go_delivered, vat_registered, in_service_area, load_curve_meter,
                   invoice_id, go_only=False):
    capacity=decimal(capacity_kva)
    if capacity<=0:raise ValueError("Puissance strictement positive requise")
    if in_service_area is not True:raise ValueError("Hors desserte : accord sur demande non qualifié")
    if capacity>30 and load_curve_meter is not True:raise ValueError("Courbe de charge requise au-delà de 30 kVA")
    if not isinstance(go_delivered,bool) or not isinstance(vat_registered,bool):raise ValueError("GO et TVA explicites requis")
    if year==2022 and capacity==2 and go_delivered:raise ValueError("Frontière GO 2 kVA ambiguë dans le barème 2022")
    rows=components.loc[components.year.eq(year) & components.technology.eq(technology)]
    if go_only:
        rows=rows.loc[rows.component.eq("guarantee_origin_only")]
        if not go_delivered:raise ValueError("Reprise GO seule exige une livraison GO")
    else:rows=rows.loc[~rows.component.eq("guarantee_origin_only")]
    eligible=rows.apply(lambda r:(decimal(r.capacity_lower_kva)<capacity or decimal(r.capacity_lower_kva)==0) and
        (pd.isna(r.capacity_upper_kva) or decimal(r.capacity_upper_kva)>=capacity),axis=1)
    rows=rows.loc[eligible]
    if rows.empty:raise ValueError("Puissance ou technologie sans barème qualifié")
    lines=[]
    for row in rows.to_dict("records"):
        if row["component"]=="printed_total":continue
        if row["component"].startswith("guarantee") and (not go_delivered or capacity<2):continue
        if not vat_registered:row=dict(row,vat_rate="0")
        lines.append(line_cost(row,injection_kwh,invoice_id=invoice_id,quantity_unit="kWh_injected"))
    return lines


def summarize(lines):
    if not lines:raise ValueError("Facture vide")
    return {name:str(sum((decimal(line[name]) for line in lines),Decimal(0))) for name in ("ht_chf","vat_chf","ttc_chf")}


def reconcile_unit_totals(components):
    results=[]
    for total in components.loc[components.component.eq("printed_total")].to_dict("records"):
        peers=components.loc[components.document_id.eq(total["document_id"]) & components.page.eq(total["page"]) &
                             components.profile.eq(total["profile"]) & components.unit.eq(total["unit"]) &
                             (components.period.eq(total["period"]) | components.period.eq("ALL")) &
                             ~components.component.eq("printed_total")]
        calculated_ht=sum((decimal(r["rate_ht"]) for r in peers.to_dict("records")),Decimal(0))
        calculated_ttc=sum((decimal(r["rate_ht"])*(1+decimal(r["vat_rate"])) for r in peers.to_dict("records")),Decimal(0))
        gap_ht=calculated_ht-decimal(total["rate_ht"])
        gap_ttc=calculated_ttc-decimal(total["printed_ttc"])
        tolerance=Decimal("0.01") # Printed total is rounded to hundredths of the native unit.
        results.append(dict(document_id=total["document_id"],page=total["page"],profile=total["profile"],period=total["period"],unit=total["unit"],
            printed_ht=total["rate_ht"],printed_ttc=total["printed_ttc"],calculated_ht=str(calculated_ht),
            calculated_ttc=str(calculated_ttc),gap_ht=str(gap_ht),gap_ttc=str(gap_ttc),
            status="unreconciled_source_total" if abs(gap_ht)>tolerance or abs(gap_ttc)>tolerance else "within_rounding",
            source_sha256=total["sha256"],is_source_correction=False))
    return pd.DataFrame(results)
