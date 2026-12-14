"""Allocation exploratoire de GO fictives et facteurs directs de marquage."""
import calendar
from datetime import date
from decimal import Decimal


def quantity(value):
    result = Decimal(str(value))
    if not result.is_finite() or result < 0:
        raise ValueError("Quantité finie non négative requise")
    return result


def expiry_date(start, end):
    """Période mensuelle ou trimestre civil ; règle du guide OFEN 2026 §3.7."""
    if start.year != end.year or start.day != 1:
        raise ValueError("Période de production non qualifiée")
    last = calendar.monthrange(end.year, end.month)[1]
    monthly = start.month == end.month and end.day == last
    quarterly = start.month in (1, 4, 7, 10) and end.month == start.month + 2 and end.day == last
    if not (monthly or quarterly):
        raise ValueError("Mois entier ou trimestre civil entier requis")
    if (monthly and start.month <= 4) or (quarterly and start.month == 1):
        return date(end.year + 1, 5, 31)
    return date(end.year + 1, end.month, calendar.monthrange(end.year + 1, end.month)[1])


def allocate(lots, demand, *, delivery_year, cancellation_on, domestic_only=False):
    """Cible renouvelable fictive 100 %, pas comptabilité réglementaire exhaustive."""
    if delivery_year < 2027 or set(demand) != {1, 2, 3, 4}:
        raise ValueError("Quatre trimestres à partir de 2027 requis")
    if cancellation_on < date(delivery_year + 1, 1, 1):
        raise ValueError("Le scénario annule après l’année de livraison complète")
    if not isinstance(domestic_only, bool):
        raise ValueError("Objectif d’origine explicite requis")
    if len({lot['lot_id'] for lot in lots}) != len(lots):
        raise ValueError("Identifiant de lot réutilisé")
    remaining = {q: quantity(demand[q]) for q in demand}
    detail = []
    # Stable first-expiry ordering, never carrying a surplus into another quarter.
    ordered = sorted(lots, key=lambda x: (expiry_date(x['production_start'], x['production_end']), x['lot_id']))
    for lot in ordered:
        if not lot['lot_id'].startswith('SIM_') or lot.get('is_simulated') is not True:
            raise ValueError("Lot fictif explicitement identifié requis")
        if not isinstance(lot['renewable'], bool) or not isinstance(lot['already_cancelled'], bool):
            raise ValueError("Statuts explicites requis")
        start, end = lot['production_start'], lot['production_end']
        if start.month != 3 * ((start.month - 1) // 3) + 1 or end.month != start.month + 2:
            raise ValueError("Lots trimestriels requis par ce simulateur")
        if lot['received_on'] < end:
            raise ValueError("Réception avant fin de production non modélisée")
        expiration = expiry_date(start, end)
        amount = quantity(lot['mwh'])
        quarter = (start.month - 1) // 3 + 1
        reason = 'eligible'
        if start.year != delivery_year:
            reason = 'wrong_production_year'
        elif lot['already_cancelled']:
            reason = 'already_cancelled'
        elif lot['received_on'] > cancellation_on:
            reason = 'not_received'
        elif cancellation_on > expiration:
            reason = 'expired'
        elif not lot['renewable']:
            reason = 'outside_renewable_target'
        elif domestic_only and lot['country'] != 'CH':
            reason = 'outside_domestic_target'
        used = min(amount, remaining[quarter]) if reason == 'eligible' else Decimal(0)
        remaining[quarter] -= used
        detail.append(dict(lot_id=lot['lot_id'], quarter=quarter, expiry_on=expiration.isoformat(),
                           available_mwh=str(amount), allocated_mwh=str(used),
                           unused_mwh=str(amount-used), eligibility=reason, is_simulated=True))
    totals = []
    for quarter in sorted(demand):
        need = quantity(demand[quarter])
        covered = need - remaining[quarter]
        eligible = sum((Decimal(r['available_mwh']) for r in detail
                        if r['quarter'] == quarter and r['eligibility'] == 'eligible'), Decimal(0))
        totals.append(dict(quarter=quarter, demand_mwh=str(need), eligible_mwh=str(eligible),
                           allocated_mwh=str(covered), deficit_mwh=str(remaining[quarter]),
                           surplus_mwh=str(max(eligible-covered, Decimal(0))),
                           coverage_pct=str(covered/need*100) if need else None, is_simulated=True))
    return detail, totals


def direct_indicators(shares, factors):
    """Parts explicites en %, tolérance d’arrondi source 0,1 point, sans renormaliser."""
    if set(shares) != set(factors):
        raise ValueError("Catégorie environnementale manquante ou inconnue")
    values = {key: quantity(value) for key, value in shares.items()}
    if any(v > 100 for v in values.values()) or abs(sum(values.values()) - 100) > Decimal('0.1'):
        raise ValueError("Somme des parts incompatible avec 100 %")
    return {name: sum((values[key]/100*quantity(factors[key][name]) for key in values), Decimal(0))
            for name in ('co2_g_kwh', 'waste_mg_kwh')}
