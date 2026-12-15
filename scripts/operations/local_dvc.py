"""DVC en dépôt autonome, cache copie local et restauration réellement vérifiée."""
import os
from pathlib import Path
import shutil
import subprocess
import sys

import yaml

from scripts.operations.bundle import verify_bundle


def archive_bundle(bundle, identity, destination):
    verify_bundle(bundle, identity)
    destination = Path(destination).resolve()
    destination.mkdir(parents=True, exist_ok=False)
    # Environnement fermé : aucun token, endpoint ou configuration distante hérité.
    environment = {'PATH': os.environ.get('PATH', ''), 'DVC_NO_ANALYTICS': 'true',
                   'DO_NOT_TRACK': '1', 'XDG_CONFIG_HOME': str(destination / 'config'),
                   'DVC_GLOBAL_CONFIG': str(destination / 'global-config'),
                   'DVC_SYSTEM_CONFIG': str(destination / 'system-config')}
    log = destination / 'commands.log'

    def command(*arguments):
        with log.open('ab') as stream:
            subprocess.run([sys.executable, '-m', 'dvc', *arguments], cwd=destination,
                           env=environment, stdout=stream, stderr=subprocess.STDOUT, check=True, timeout=120)

    command('init', '--no-scm')
    command('config', 'core.analytics', 'false')
    command('config', 'cache.type', 'copy')
    shutil.copytree(bundle, destination / 'snapshot')
    command('add', 'snapshot')
    # Préserver la copie puis demander à DVC de restituer un espace de travail absent.
    (destination / 'snapshot').rename(destination / 'snapshot-before-restore')
    command('checkout', 'snapshot.dvc')
    manifest = verify_bundle(destination / 'snapshot', identity)
    command('status', '--json')
    config = (destination / '.dvc/config').read_text()
    if 'remote' in config:
        raise ValueError('Stockage distant interdit.')
    pointer = yaml.safe_load((destination / 'snapshot.dvc').read_text())
    return dict(bundle_id=identity, files=len(manifest['files']), restored=True,
                cache_mode='copy', remote_configured=False, pointer=pointer)
