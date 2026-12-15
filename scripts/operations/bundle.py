"""Paquet fermé de service, vérifiable sans désérialisation de modèles."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def checksum(raw):
    return sha256(raw).hexdigest()


def safe_path(root, relative):
    relative = Path(relative)
    if relative.is_absolute() or '..' in relative.parts or not relative.parts:
        raise ValueError('Chemin hors paquet.')
    root = Path(root).resolve()
    path = root / relative
    # Aucun lien, même interne : le paquet doit être autonome.
    if any((root / Path(*relative.parts[:i])).is_symlink() for i in range(1, len(relative.parts) + 1)):
        raise ValueError('Lien interdit dans le paquet.')
    if not path.resolve().is_relative_to(root):
        raise ValueError('Chemin hors paquet.')
    return path


def inventory(root):
    """La liste provient des contrats de service, jamais d'un parcours des données."""
    from scripts.copilot.corpus import Corpus
    from scripts.dashboard.catalog import DATASETS, Repository

    repository, corpus = Repository(root), Corpus(root)
    names = {'config/dashboard_sources.json', 'config/copilot_corpus.json', *corpus.hashes}
    for key, spec in DATASETS.items():
        repository.evidence(key)
        run, _ = repository.manifest(spec.phase)
        prefix = run.relative_to(root).as_posix()
        names.update((f'{prefix}/manifest.json', f'{prefix}/tables/{spec.table}.csv'))
    return {name: checksum(safe_path(root, name).read_bytes()) for name in sorted(names)}


def verify_bundle(root, expected_id):
    """L'empreinte attendue est fournie hors paquet par l'opérateur."""
    root = Path(root)
    raw = safe_path(root, 'bundle.json').read_bytes()
    if checksum(raw) != expected_id:
        raise ValueError('Identifiant de paquet incorrect.')
    manifest = json.loads(raw)
    if (manifest['schema_version'] != 1 or manifest['distribution'] != 'local_only'
            or manifest['promotion_allowed'] is not False):
        raise ValueError('Contrat de paquet incorrect.')
    expected = manifest['files']
    actual = {p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file() or p.is_symlink()}
    if actual != set(expected) | {'bundle.json'}:
        raise ValueError('Fichier absent ou supplémentaire dans le paquet.')
    for name, digest in expected.items():
        if checksum(safe_path(root, name).read_bytes()) != digest:
            raise ValueError('Contenu du paquet altéré.')
    return manifest


def build_bundle(root, destination):
    root, destination = Path(root).resolve(), Path(destination).resolve()
    files = inventory(root)
    manifest = dict(schema_version=1, distribution='local_only', promotion_allowed=False, files=files)
    raw = encoded(manifest)
    identity = checksum(raw)
    destination.mkdir(parents=True, exist_ok=True)
    target = destination / identity
    if target.exists():
        verify_bundle(target, identity)
        return target, identity
    with TemporaryDirectory(prefix='.bundle-', dir=destination) as temporary:
        staging = Path(temporary)
        for name, digest in files.items():
            source = safe_path(root, name).read_bytes()
            if checksum(source) != digest:
                raise ValueError('Source modifiée pendant la copie.')
            output = safe_path(staging, name)
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_bytes(source)
        (staging / 'bundle.json').write_bytes(raw)
        verify_bundle(staging, identity)
        # Lecture possible par le groupe propriétaire ajouté explicitement au conteneur.
        staging.chmod(0o750)
        # rename ne remplace jamais un paquet non vide ; aucune ancienne preuve écrasée.
        staging.rename(target)
    return target, identity


def restore_bundle(source, destination, expected_id):
    source, destination = Path(source), Path(destination)
    verify_bundle(source, expected_id)
    if destination.exists():
        raise FileExistsError('La restauration exige un nouvel emplacement.')
    shutil.copytree(source, destination)
    verify_bundle(destination, expected_id)
    return destination


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument('--destination', type=Path, required=True)
    args = parser.parse_args()
    target, identity = build_bundle(args.root, args.destination)
    print(json.dumps(dict(bundle_id=identity, path=str(target), distribution='local_only')))


if __name__ == '__main__':
    main()
