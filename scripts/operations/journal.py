"""Segments bornés, append-only, verrou interprocessus ; archives conservées."""
from datetime import UTC, datetime
import fcntl
import json
import os
from pathlib import Path
from uuid import uuid4

from scripts.operations.bundle import checksum, encoded, safe_path


class SegmentedAuditLog:
    """Adaptateur du journal métier existant, un verrou stable par répertoire."""

    def __init__(self, directory, max_bytes=1024 * 1024):
        self.directory, self.max_bytes = Path(directory), max_bytes
        if max_bytes < 256:
            raise ValueError('Segment trop petit.')

    def append(self, event):
        raw = (json.dumps(event, sort_keys=True, ensure_ascii=False, allow_nan=False) + '\n').encode()
        if len(raw) > self.max_bytes:
            raise ValueError('Événement trop grand ; appel suspendu.')
        self.directory.mkdir(parents=True, exist_ok=True, mode=0o700)
        lock_path = safe_path(self.directory, 'writer.lock')
        lock = os.open(lock_path, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
        try:
            fcntl.flock(lock, fcntl.LOCK_EX)
            current = safe_path(self.directory, 'events.jsonl')
            if current.exists() and current.stat().st_size + len(raw) > self.max_bytes:
                suffix = datetime.now(UTC).strftime('%Y%m%dT%H%M%S%fZ') + '-' + uuid4().hex
                current.rename(safe_path(self.directory, f'events-{suffix}.jsonl'))
            descriptor = os.open(current, os.O_APPEND | os.O_CREAT | os.O_WRONLY | os.O_NOFOLLOW, 0o600)
            try:
                if os.write(descriptor, raw) != len(raw):
                    raise OSError('Écriture de journal incomplète.')
                os.fsync(descriptor)
            finally:
                os.close(descriptor)
        finally:
            os.close(lock)


def backup_log(directory, destination):
    """Copie cohérente sous le même verrou ; aucun segment existant supprimé."""
    directory, destination = Path(directory), Path(destination)
    lock = os.open(safe_path(directory, 'writer.lock'), os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    try:
        fcntl.flock(lock, fcntl.LOCK_EX)
        destination.mkdir(parents=True, exist_ok=False)
        hashes = {}
        for path in sorted(directory.glob('*.jsonl')):
            raw = safe_path(directory, path.name).read_bytes()
            hashes[path.name] = checksum(raw)
            (destination / path.name).write_bytes(raw)
        (destination / 'archive.json').write_bytes(encoded(hashes))
        return checksum(encoded(hashes))
    finally:
        os.close(lock)


def restore_log(archive, destination, expected_id):
    archive, destination = Path(archive), Path(destination)
    raw = safe_path(archive, 'archive.json').read_bytes()
    if checksum(raw) != expected_id:
        raise ValueError('Archive de journal altérée.')
    hashes = json.loads(raw)
    files = {}
    for name, digest in hashes.items():
        if not name.endswith('.jsonl') or Path(name).name != name:
            raise ValueError('Segment hors contrat.')
        data = safe_path(archive, name).read_bytes()
        if checksum(data) != digest:
            raise ValueError('Segment de journal altéré.')
        files[name] = data
    destination.mkdir(parents=True, exist_ok=False)
    for name, data in files.items():
        (destination / name).write_bytes(data)
    return len(files)
