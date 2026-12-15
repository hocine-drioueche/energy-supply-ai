"""Import explicite des versions JSON en MLflow local, sans charger de modèle."""
from io import BytesIO
import json
import math
import os
from pathlib import Path

import pandas as pd

from scripts.operations.bundle import checksum, encoded
from scripts.operations.monitor import phase04_inputs


def import_registry(root, destination):
    # Aucun serveur de tracking, plugin de télémétrie ou credential distant.
    os.environ['MLFLOW_DISABLE_TELEMETRY'] = 'true'
    os.environ['MLFLOW_DISABLE_AGENT_HINT'] = 'true'
    from mlflow.tracking import MlflowClient
    from mlflow.entities import Metric, Param

    run, manifest, read = phase04_inputs(root)
    entries = json.loads(read('registry.json'))
    scores = pd.read_csv(BytesIO(read('tables/test_metrics.csv')))
    # Valider toutes les sources avant toute écriture dans le registre.
    models = [(entry, read(entry['path'])) for entry in entries]
    if any(item['promotion_allowed'] is not False or
           checksum(json.dumps(json.loads(raw)['model'], sort_keys=True).encode()) != item['model_sha256']
           for item, raw in models):
        raise ValueError('Modèle non conforme.')
    destination = Path(destination).resolve()
    destination.mkdir(parents=True, exist_ok=False)
    uri = f'sqlite:///{destination / "tracking.db"}'
    client = MlflowClient(tracking_uri=uri, registry_uri=uri)
    experiment = client.create_experiment('phase04-retrospective', artifact_location=(destination / 'artifacts').as_uri())
    receipts = []
    for entry, raw in models:
        identity = {key: entry[key] for key in ('target', 'horizon', 'recipe', 'family')}
        model = json.loads(raw)
        tags = {'promotion_allowed': 'false', 'historical_availability_proven': 'false',
                'source_manifest_sha256': checksum((run / 'manifest.json').read_bytes()),
                'model_sha256': entry['model_sha256'], 'descriptor_file_sha256': checksum(raw),
                'scope': 'public_CH_NE_retrospective',
                'promotion_blockers': 'historical availability unproven; undercoverage; future evaluation missing'}
        active = client.create_run(experiment, tags=tags)
        run_id = active.info.run_id
        selected = scores.loc[(scores.target == entry['target']) & (scores.horizon == entry['horizon']) &
                              (scores.recipe == entry['recipe'])] if entry['family'] == 'frozen' else scores.iloc[:0]
        metrics = {}
        if len(selected) == 1:
            metrics = {key: float(value) for key, value in selected.iloc[0].items()
                       if key not in ('phase', 'target', 'horizon', 'recipe') and math.isfinite(float(value))}
        params = dict(identity, is_selected=entry['is_selected'],
                      descriptor_sha256=checksum(encoded(model)), evaluation='test_2025' if metrics else 'unavailable')
        params.update({f'model.{key}': str(value) for key, value in model['model'].items()
                       if isinstance(value, (str, int, float, bool)) and len(str(value)) <= 250})
        client.log_batch(run_id, params=[Param(key, str(value)) for key, value in params.items()],
                         metrics=[Metric(key, value, timestamp=0, step=0) for key, value in metrics.items()])
        client.log_artifact(run_id, str(run / entry['path']), artifact_path='descriptor')
        name = f'energy_{entry["target"]}_h{entry["horizon"]}_{entry["recipe"]}'
        if not client.search_registered_models(filter_string=f"name = '{name}'"):
            client.create_registered_model(name, tags={'promotion_allowed': 'false'})
        version = client.create_model_version(name, f'runs:/{run_id}/descriptor', run_id=run_id, tags=tags)
        client.set_terminated(run_id)
        # Rapprochement par l'API du registre, pas seulement le reçu local.
        actual = client.get_run(run_id)
        saved = client.get_model_version(name, version.version)
        if actual.data.metrics != metrics or actual.data.params != {key: str(value) for key, value in params.items()}:
            raise ValueError('Expérience MLflow divergente.')
        if saved.run_id != run_id or saved.tags['promotion_allowed'] != 'false':
            raise ValueError('Version MLflow divergente.')
        downloaded = Path(client.download_artifacts(run_id, 'descriptor/' + Path(entry['path']).name))
        if checksum(downloaded.read_bytes()) != checksum(raw):
            raise ValueError('Artefact MLflow divergent.')
        receipts.append(dict(**identity, model_sha256=entry['model_sha256'], metrics=metrics,
                             descriptor_file_sha256=checksum(raw), promotion_allowed=False,
                             version=int(version.version), parameters=params))
    names = {f'energy_{e["target"]}_h{e["horizon"]}_{e["recipe"]}' for e in entries}
    if any(client.get_registered_model(name).aliases for name in names):
        raise ValueError('Alias non autorisé dans le registre.')
    return dict(models=receipts, runs=len(receipts), registered_models=len(names),
                source_artifacts=len(manifest['artifacts']), promotion_allowed=False, aliases={})
