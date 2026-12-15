"""Diagnostic borné du clone et du paquet local, sans collecte ni LLM."""
import argparse
import json
from pathlib import Path

from scripts.dashboard.catalog import ROOT, EvidenceError
from scripts.operations.bundle import checksum, encoded, inventory
from scripts.release.contract import validate_matrix


def diagnose(root):
    root = Path(root)
    matrix = validate_matrix(root)
    config = json.loads((root / 'config/dashboard_sources.json').read_bytes())
    missing_phases = [phase for phase, entry in config['sources'].items()
                      if not (root / entry['run'] / 'manifest.json').is_file()]
    if missing_phases:
        return dict(status='source_only', matrix=matrix, missing_local_phases=sorted(missing_phases),
                    action='Restore the operator-approved local evidence; never infer or fetch substitute data.')
    try:
        files = inventory(root)
        # Identifiant équivalent au constructeur de paquet, sans nouvelle copie de données.
        identity = checksum(encoded(dict(schema_version=1, distribution='local_only', promotion_allowed=False, files=files)))
        expected = json.loads((root / 'config/service_bundle.json').read_bytes())['bundle_id']
        if identity != expected:
            raise EvidenceError('Identifiant local différent du paquet approuvé.')
        return dict(status='ready_local', matrix=matrix, bundle_id=identity, files=len(files),
                    promotion_allowed=False, external_llm=False)
    except (OSError, ValueError, KeyError):
        return dict(status='evidence_unavailable', matrix=matrix,
                    action='Restore the approved local evidence; application data calls must remain suspended.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    args = parser.parse_args()
    print(json.dumps(diagnose(args.root), ensure_ascii=False))
