"""VaR empirique et ES exacte par masse de queue ; contributions non tronquées."""
from decimal import Decimal,ROUND_CEILING
from itertools import combinations
from math import factorial

import numpy as np


def tail_weights(losses,level):
    losses=np.asarray(losses,dtype=float)
    if losses.ndim!=1 or not len(losses) or not np.isfinite(losses).all() or not 0<level<1:
        raise ValueError("Pertes ou niveau de risque non qualifiés")
    count=len(losses)
    alpha=Decimal(str(level))
    rank=int((alpha*count).to_integral_value(rounding=ROUND_CEILING))
    quantile=float(np.partition(losses,rank-1)[rank-1])
    mass=float((Decimal(1)-alpha)*count)
    weights=(losses>quantile).astype(float)
    ties=losses==quantile
    remaining=mass-weights.sum()
    if remaining < -1e-9 or remaining>ties.sum()+1e-9:
        raise ValueError("Masse de queue incohérente")
    weights[ties]=max(0.,remaining)/ties.sum()
    return quantile,weights


def risk_measures(losses,level):
    losses=np.asarray(losses,dtype=float)
    quantile,weights=tail_weights(losses,level)
    return dict(samples=len(losses),level=level,mean_loss_chf=float(losses.mean()),var_chf=quantile,
                es_chf=float(np.dot(weights,losses)/weights.sum()),tail_mass=weights.sum(),
                tail_support=int(np.count_nonzero(weights)))


def shapley_cost_attribution(corners):
    """Trois facteurs P,V,F ; les effets croisés sont répartis exactement."""
    if set(corners)!=set(range(8)):
        raise ValueError("Huit sommets prix/volume/change requis")
    result={}
    for factor in range(3):
        contribution=np.zeros_like(np.asarray(corners[0],dtype=float))
        others=[i for i in range(3) if i!=factor]
        for size in range(3):
            for subset in combinations(others,size):
                mask=sum(1<<j for j in subset)
                weight=factorial(size)*factorial(2-size)/factorial(3)
                contribution+=weight*(corners[mask|(1<<factor)]-corners[mask])
        result[factor]=contribution
    return result
