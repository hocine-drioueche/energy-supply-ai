"""Signaux historiques vérifiés, jamais assimilés à une surveillance temps réel."""
from io import BytesIO
import json

import pandas as pd

from scripts.dashboard.catalog import Repository
from scripts.operations.bundle import checksum, safe_path


def phase04_inputs(root):
    repository = Repository(root)
    run, manifest = repository.manifest('04')

    def read(name):
        raw = safe_path(run, name).read_bytes()
        if checksum(raw) != manifest['artifacts'][name]:
            raise ValueError('Preuve de phase 04 altérée.')
        return raw

    return run, manifest, read


def snapshot(root):
    _, _, read = phase04_inputs(root)
    watch = pd.read_csv(BytesIO(read('tables/monitor_rolling_watch.csv')), keep_default_na=False)
    drift = pd.read_csv(BytesIO(read('tables/monitor_feature_drift.csv')), keep_default_na=False)
    registry = json.loads(read('registry.json'))
    flags = ['qualified', 'error_watch', 'coverage_watch', 'bias_watch']
    # Conversion stricte : le texte "False" n'est pas une valeur vraie Python.
    for column in flags:
        if not set(watch[column].astype(str)).issubset({'True', 'False'}):
            raise ValueError('Signal de surveillance invalide.')
    if not set(drift.drift_watch.astype(str)).issubset({'True', 'False'}):
        raise ValueError('Signal de dérive invalide.')
    if any(entry['promotion_allowed'] is not False for entry in registry):
        raise ValueError('Promotion non autorisée.')
    return dict(mode='retrospective_only', promotion_allowed=False, automatic_action=False,
                period=dict(start=watch.delivery_date.min(), end=watch.delivery_date.max()),
                windows=len(watch), **{column: int(watch[column].astype(str).eq('True').sum()) for column in flags},
                feature_windows=len(drift), drift_watches=int(drift.drift_watch.astype(str).eq('True').sum()),
                missing_psi=int(drift.psi.astype(str).eq('').sum()),
                model_versions=len(registry),
                freshness='Historical snapshot; no operational freshness SLA or live demand feed.',
                interpretation='Overlapping descriptive signals; no sequential false-alarm guarantee.')
