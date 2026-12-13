"""Scénarios conjoints en blocs et risque de volume fictif, graines séparées."""
import numpy as np

from scripts.portfolio.protocol import PROTOCOL


def volume_factor(normal_price,noise,*,cv,persistence,dependence):
    if cv<0 or not 0<=persistence<1 or not -1<=dependence<=1:
        raise ValueError("Hypothèse de dépendance/volume invalide")
    normal_price,noise=np.asarray(normal_price,dtype=float),np.asarray(noise,dtype=float)
    if normal_price.shape!=noise.shape or noise.ndim!=2:raise ValueError("Facteurs de volume non alignés")
    persistent=np.empty_like(noise)
    persistent[:,0]=noise[:,0]
    for day in range(1,noise.shape[1]):
        persistent[:,day]=persistence*persistent[:,day-1]+np.sqrt(1-persistence**2)*noise[:,day]
    sigma=np.sqrt(np.log1p(cv**2))
    driver=dependence*normal_price+np.sqrt(1-dependence**2)*persistent
    result=np.exp(sigma*driver-.5*sigma**2)
    if not np.isfinite(result).all():raise ValueError("Volume non fini")
    return result


def generate_paths(calibration,calendar,*,count=None,block_days=None,cv=None,dependence=None,seed=None):
    count=PROTOCOL["scenarios"] if count is None else count
    block_days=PROTOCOL["block_days"] if block_days is None else block_days
    cv=PROTOCOL["volume_cv"] if cv is None else cv
    dependence=PROTOCOL["price_volume_rank_dependence"] if dependence is None else dependence
    seed=PROTOCOL["seed"] if seed is None else seed
    if count<=0 or block_days<=0:raise ValueError("Nombre de scénarios ou longueur de bloc invalide")
    first_seed,second_seed=np.random.SeedSequence(seed).spawn(2)
    blocks_rng=np.random.default_rng(first_seed)
    volume_rng=np.random.default_rng(second_seed)
    days=len(calendar)
    price=np.empty((count,days))
    returns=np.empty_like(price)
    ranks=np.empty_like(price)
    starts=np.empty((count,(days+block_days-1)//block_days),dtype=np.int32)
    source_dates=calibration.index
    source=calibration[["price_residual","fx_log_innovation","price_rank_normal"]].to_numpy(dtype=float)
    for block,offset in enumerate(range(0,days,block_days)):
        length=min(block_days,days-offset)
        target=calendar.index[offset]
        eligible=np.flatnonzero((source_dates.month==target.month)&(source_dates.day_of_week==target.day_of_week)&
                                (np.arange(len(source_dates))+length<=len(source_dates)))
        if not len(eligible):raise ValueError("Aucun bloc historique admissible")
        drawn=blocks_rng.choice(eligible,size=count,replace=True)
        starts[:,block]=drawn
        indexes=drawn[:,None]+np.arange(length)[None,:]
        block_values=source[indexes]
        price[:,offset:offset+length]=block_values[:,:,0]+calendar.budget_price_eur_mwh.iloc[offset:offset+length].to_numpy()
        returns[:,offset:offset+length]=block_values[:,:,1]
        ranks[:,offset:offset+length]=block_values[:,:,2]
    if "fx_publication_day" in calendar:
        returns[:,~calendar.fx_publication_day.to_numpy(dtype=bool)]=0.
    fx=PROTOCOL["budget_chf_per_eur"]*np.exp(np.cumsum(returns,axis=1))
    multiplier=volume_factor(ranks,volume_rng.standard_normal((count,days)),cv=cv,
                             persistence=PROTOCOL["volume_persistence"],dependence=dependence)
    demand=multiplier*calendar.demand_mwh.to_numpy()
    if not np.isfinite(price).all() or not np.isfinite(fx).all() or not (fx>0).all():
        raise ValueError("Scénario de marché non fini")
    return dict(price=price,fx=fx,demand=demand,draw_starts=starts)
