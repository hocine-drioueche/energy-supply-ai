"""Calibrage sur indices publics historiques, distinct des contrats et volumes fictifs."""
import duckdb
import numpy as np
import pandas as pd
from scipy.special import ndtri

from scripts.analysis.phase03 import DATABASE,input_snapshot
from scripts.portfolio.protocol import PROTOCOL


def load_market():
    with duckdb.connect(str(DATABASE),read_only=True) as db:
        db.execute("SET TimeZone='UTC'")
        db.execute("SET threads=1")
        before=input_snapshot(db)
        prices=db.execute("SELECT period_start AS date,price_eur_mwh::DOUBLE AS price_eur_mwh "
                          "FROM ofen_baseload_daily WHERE period_start>='2017-01-01' AND period_start<'2026-01-01' ORDER BY date").df()
        fx=db.execute("SELECT reference_date AS fx_quote_date,rate::DOUBLE AS chf_per_eur "
                      "FROM ecb_fx WHERE series_key='EXR.D.CHF.EUR.SP00.A' AND reference_date>='2016-12-01' "
                      "AND reference_date<'2026-01-01' ORDER BY reference_date").df()
        expected=db.execute("SELECT date,expected_publication FROM ecb_fx_calendar "
                            "WHERE date>='2016-12-31' AND date<'2026-01-01' ORDER BY date").df()
        if input_snapshot(db)!=before:raise ValueError("Catalogue modifié pendant la lecture")
    for frame,column in [(prices,"date"),(fx,"fx_quote_date"),(expected,"date")]:
        frame[column]=pd.to_datetime(frame[column])
        if frame[column].duplicated().any():raise ValueError("Clé de marché dupliquée")
    dates=pd.date_range("2016-12-31","2025-12-31",name="date")
    if not expected.date.equals(pd.Series(dates,name="date")):
        raise ValueError("Calendrier BCE qualifié incomplet")
    missing=expected.loc[expected.expected_publication&~expected.date.isin(fx.fx_quote_date)]
    if len(missing):raise ValueError("Fixing absent sur une journée de publication attendue")
    aligned=pd.merge_asof(pd.DataFrame(dict(date=dates)),fx,left_on="date",right_on="fx_quote_date",
                          direction="backward",tolerance=pd.Timedelta(days=7))
    if aligned.chf_per_eur.isna().any() or aligned.chf_per_eur.le(0).any():
        raise ValueError("Change absent ou non positif ; pas de remplissage depuis le futur")
    aligned["fx_age_days"]=(aligned.date-aligned.fx_quote_date).dt.days
    aligned=aligned.merge(expected,on="date",how="left",validate="one_to_one")
    aligned["fx_log_change"]=np.log(aligned.chf_per_eur/aligned.chf_per_eur.shift(1))
    market=prices.merge(aligned,on="date",how="left",validate="one_to_one").set_index("date")
    if not market.index.equals(pd.date_range("2017-01-01","2025-12-31",name="date")):
        raise ValueError("Historique de prix incomplet")
    if market[["price_eur_mwh","fx_log_change"]].isna().any().any():raise ValueError("Facteur de marché absent")
    calibration=market.loc[(market.index>=PROTOCOL["calibration_start"])&(market.index<PROTOCOL["calibration_end_exclusive"])].copy()
    monthly=calibration.groupby(calibration.index.month).price_eur_mwh.mean()
    calibration["price_residual"]=calibration.price_eur_mwh-calibration.index.month.map(monthly)
    mean_return=calibration.loc[calibration.expected_publication,"fx_log_change"].mean()
    calibration["fx_log_innovation"]=calibration.fx_log_change-mean_return*calibration.expected_publication.astype(float)
    rank=calibration.price_residual.rank(method="average").to_numpy()
    calibration["price_rank_normal"]=ndtri((rank-.5)/len(calibration))
    calibrator=dict(price_month_means={str(k):float(v) for k,v in monthly.items()},
                    centered_fx_log_mean_per_publication=float(mean_return),first=calibration.index.min().date().isoformat(),
                    last=calibration.index.max().date().isoformat(),observations=len(calibration),
                    fx_max_age_days=int(market.fx_age_days.max()),future_fill=False,
                    interpretation="Retrospective public indices; simulated contract index date convention")
    return market,calibration,calibrator,before


def normal_score_from_calibration(values,reference):
    reference=np.sort(np.asarray(reference,dtype=float))
    values=np.asarray(values,dtype=float)
    left=np.searchsorted(reference,values,side="left")
    right=np.searchsorted(reference,values,side="right")
    ranks=(left+right)/2
    probability=np.clip(ranks/len(reference),.5/len(reference),1-.5/len(reference))
    return ndtri(probability)
