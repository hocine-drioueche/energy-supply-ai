"""Archive déterministe du code et des documents autorisés, sans données métier."""
from io import BytesIO
import json
from pathlib import Path
import subprocess
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from scripts.operations.bundle import checksum, encoded, safe_path

FOLDERS = {'app', 'scripts', 'tests', 'config', 'docs', '.github', '.streamlit'}
ROOT_FILES = {'AGENTS.md', 'README.md', 'pyproject.toml', 'requirements.txt', 'requirements.lock',
              'requirements-dev.txt', '.gitignore', '.gitattributes', '.dockerignore'}
SUFFIXES = {'.py', '.md', '.json', '.toml', '.yaml', '.yml', '.txt'}


def allowed_name(name):
    path = Path(name)
    if (not path.parts or path.is_absolute() or '..' in path.parts or
            'investing' in name.lower() or any(part.startswith('.env') or
            part in {'__pycache__', '.aws'} for part in path.parts)):
        return False
    return (name in ROOT_FILES or (path.parts[0] in FOLDERS and path.suffix in SUFFIXES) or
            (path.parts[0] == 'deployment' and (path.name == 'Dockerfile' or path.suffix in {'.yaml', '.yml'})))


def source_inventory(root):
    root = Path(root)
    # L'archive livrée fonctionne aussi hors d'un checkout Git (tests et doctor).
    manifest_path = root / 'release-manifest.json'
    if manifest_path.is_file():
        manifest = json.loads(safe_path(root, 'release-manifest.json').read_bytes())
        if manifest['distribution'] != 'source_only_no_business_data':
            raise ValueError('Manifeste de sources invalide.')
        for name, digest in manifest['files'].items():
            if not allowed_name(name) or checksum(safe_path(root, name).read_bytes()) != digest:
                raise ValueError('Source de l’archive altérée.')
        return manifest['files']
    result = subprocess.run(['git', 'ls-files', '--cached', '--others', '--exclude-standard', '-z'],
                            cwd=root, capture_output=True, check=True)
    files = {}
    for name in sorted(set(result.stdout.decode().rstrip('\0').split('\0'))):
        if allowed_name(name):
            files[name] = checksum(safe_path(root, name).read_bytes())
    if not files:
        raise ValueError('Inventaire de livraison vide.')
    return files


def build_archive(root, destination):
    root, destination = Path(root), Path(destination)
    if destination.exists():
        raise FileExistsError('Archive existante conservée.')
    files = source_inventory(root)
    manifest = dict(schema_version=1, distribution='source_only_no_business_data', files=files,
                    portfolio_data='not_included', credentials='not_included')
    content = {'release-manifest.json': encoded(manifest)}
    for name, digest in files.items():
        raw = safe_path(root, name).read_bytes()
        if checksum(raw) != digest:
            raise ValueError('Source modifiée pendant la construction.')
        content[name] = raw
    stream = BytesIO()
    with ZipFile(stream, 'w', compression=ZIP_DEFLATED) as archive:
        for name, raw in sorted(content.items()):
            info = ZipInfo(name, date_time=(2000, 1, 1, 0, 0, 0))
            info.compress_type = ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            archive.writestr(info, raw)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open('xb') as output:
        output.write(stream.getvalue())
    verify_archive(destination)
    return dict(sha256=checksum(stream.getvalue()), files=len(files), manifest=manifest)


def verify_archive(path):
    with ZipFile(path) as archive:
        names = archive.namelist()
        if len(names) != len(set(names)):
            raise ValueError('Entrée ZIP dupliquée.')
        manifest = json.loads(archive.read('release-manifest.json'))
        files = manifest['files']
        if manifest['distribution'] != 'source_only_no_business_data' or set(names) != set(files) | {'release-manifest.json'}:
            raise ValueError('Contrat d’archive invalide.')
        for name, digest in files.items():
            if not allowed_name(name):
                raise ValueError('Fichier interdit dans l’archive.')
            if checksum(archive.read(name)) != digest:
                raise ValueError('Fichier ZIP altéré.')
        return manifest
