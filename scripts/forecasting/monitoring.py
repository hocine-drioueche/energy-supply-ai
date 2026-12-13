"""Surveillance rétrospective ; les signaux ne déclenchent aucune promotion."""
import numpy as np
import pandas as pd

from scripts.forecasting.protocol import PROTOCOL


def population_stability(reference, current):
    reference=np.asarray(reference,dtype=float)
    current=np.asarray(current,dtype=float)
    reference=reference[np.isfinite(reference)]
    current=current[np.isfinite(current)]
    if len(reference)<50 or len(current)<20:
        return None
    edges=np.unique(np.quantile(reference,np.linspace(0,1,11)))
    if len(edges)<3:
        return None
    edges[0],edges[-1]=-np.inf,np.inf
    left=np.histogram(reference,bins=edges)[0]+.5
    right=np.histogram(current,bins=edges)[0]+.5
    left,right=left/left.sum(),right/right.sum()
    return float(np.sum((right-left)*np.log(right/left)))


def rolling_watch(selected, reference):
    selected=selected.copy()
    selected["delivery_date"]=pd.to_datetime(selected.delivery_date)
    selected=selected.set_index("delivery_date").sort_index().asfreq("D")
    reference=reference.copy()
    reference["delivery_date"]=pd.to_datetime(reference.delivery_date)
    reference=reference.set_index("delivery_date").reindex(selected.index)
    policy=PROTOCOL["monitoring"]
    valid=selected[["actual_mwh","predicted_mwh","lower_90_mwh","upper_90_mwh"]].notna().all(axis=1)&reference.predicted_mwh.notna()
    absolute=(selected.predicted_mwh-selected.actual_mwh).abs().where(valid)
    ref_absolute=(reference.predicted_mwh-selected.actual_mwh).abs().where(valid)
    window=policy["rolling_days"]
    minimum=policy["min_days"]
    result=pd.DataFrame(index=selected.index)
    result["samples"]=valid.rolling(window).sum()
    result["mae_mwh"]=absolute.rolling(window,min_periods=minimum).mean()
    result["reference_mae_mwh"]=ref_absolute.rolling(window,min_periods=minimum).mean()
    result["relative_mae"]=result.mae_mwh/result.reference_mae_mwh.where(result.reference_mae_mwh.gt(0))
    covered=((selected.actual_mwh>=selected.lower_90_mwh)&(selected.actual_mwh<=selected.upper_90_mwh)).astype(float).where(valid)
    result["coverage90"]=covered.rolling(window,min_periods=minimum).mean()
    result["bias_mwh"]=(selected.predicted_mwh-selected.actual_mwh).where(valid).rolling(window,min_periods=minimum).mean()
    mean_actual=selected.actual_mwh.abs().where(valid).rolling(window,min_periods=minimum).mean()
    result["relative_abs_bias"]=result.bias_mwh.abs()/mean_actual.where(mean_actual.gt(0))
    result["qualified"]=result.samples.ge(minimum)&result.mae_mwh.notna()
    result["error_watch"]=result.qualified&result.mae_mwh.gt(policy["relative_mae_watch"]*result.reference_mae_mwh)
    result["coverage_watch"]=result.qualified&result.coverage90.lt(policy["coverage90_watch"])
    result["bias_watch"]=result.qualified&result.relative_abs_bias.gt(policy["relative_abs_bias_watch"])
    return result


def run_monitoring(out, frames, choices, frozen_models, monitor):
    watches,drifts=[],[]
    for choice in choices:
        target,horizon,recipe=choice["target"],choice["horizon"],choice["selected_recipe"]
        selected=monitor.loc[monitor.target.eq(target)&monitor.horizon.eq(horizon)&monitor.recipe.eq(recipe)]
        reference=monitor.loc[monitor.target.eq(target)&monitor.horizon.eq(horizon)&monitor.recipe.eq("seasonal_week")]
        watch=rolling_watch(selected,reference)
        watch["target"],watch["horizon"],watch["recipe"]=target,horizon,recipe
        watches.append(watch.reset_index())
        model,_=frozen_models[target,horizon,recipe]
        frame=frames[target,horizon]
        cutoff=pd.Timestamp(model["training_last"])
        training=frame.loc[(frame.index<=cutoff)&frame.history_ready]
        current=frame.loc[(frame.index>="2026-01-01")&frame.history_ready&frame.actual_mwh.notna()]
        fields=["load_last_known_mw"]
        if "weather_neu_last_c" in model["features"]:
            fields.append("weather_neu_last_c")
        for month,group in current.groupby(pd.Grouper(freq="MS")):
            for column in fields:
                reference_values=training.loc[training.index.month==month.month,column]
                psi=population_stability(reference_values,group[column])
                drifts.append(dict(target=target,horizon=horizon,recipe=recipe,month=month,feature=column,
                                   reference_samples=int(reference_values.notna().sum()),current_samples=int(group[column].notna().sum()),
                                   current_missing=int(group[column].isna().sum()),psi=psi,
                                   drift_watch=psi is not None and psi>=PROTOCOL["monitoring"]["psi_watch"],
                                   reference="training observations from same calendar month"))
    watches=pd.concat(watches,ignore_index=True)
    drifts=pd.DataFrame(drifts)
    out.table("monitor_rolling_watch",watches)
    out.table("monitor_feature_drift",drifts)
    return dict(qualified_windows=int(watches.qualified.sum()),error_watches=int(watches.error_watch.sum()),
                coverage_watches=int(watches.coverage_watch.sum()),bias_watches=int(watches.bias_watch.sum()),
                feature_drift_watches=int(drifts.drift_watch.sum()),
                interpretation="Overlapping descriptive signals; no formal sequential false-alarm guarantee or automatic action")
