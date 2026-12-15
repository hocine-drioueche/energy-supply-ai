"""Contexte d'image fermé, sans données, secrets ou fichiers non sélectionnés."""
import argparse
from pathlib import Path
import shutil

from scripts.operations.bundle import checksum, encoded, safe_path


def build_context(root, destination):
    root, destination = Path(root), Path(destination)
    names = {'requirements.txt', 'requirements.lock', 'deployment/Dockerfile'}
    # Seuls les modules exécutables Python, sans caches ni fichiers de données.
    for folder in ('app', 'scripts'):
        names.update(path.relative_to(root).as_posix() for path in (root / folder).rglob('*.py'))
    files = {name: checksum(safe_path(root, name).read_bytes()) for name in sorted(names)}
    destination.mkdir(parents=True, exist_ok=False)
    for name in files:
        output = safe_path(destination, 'Dockerfile' if name == 'deployment/Dockerfile' else name)
        output.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(safe_path(root, name), output)
    (destination / 'context.json').write_bytes(encoded(files))
    return dict(files=files, context_id=checksum(encoded(files)), data_included=False)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument('--destination', type=Path, required=True)
    args = parser.parse_args()
    result = build_context(args.root, args.destination)
    print(result['context_id'])
