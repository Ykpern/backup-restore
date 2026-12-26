"""Execute an isolated backup-and-restore operation, build file digest manifests before and after, verify archive integrity and report compression statistics."""
from archive_backup import backup, restore
from tempfile import TemporaryDirectory
from pathlib import Path
import hashlib

def digests(root):
    return {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob('*') if p.is_file()}

def base_run(data):
    with TemporaryDirectory() as d:
        root = Path(d)
        src = root / 'source'
        src.mkdir()
        archive = root / 'backup.zip'
        dest = root / 'restored'
        total = 0
        for name, text in data['files'].items():
            p = (src / name).resolve()
            if not p.is_relative_to(src) or p == src:
                raise ValueError('Invalid path')
            p.parent.mkdir(parents=True, exist_ok=True)
            raw = text.encode()
            p.write_bytes(raw)
            total += len(raw)
        original = digests(src)
        backup(src, archive)
        restore(archive, dest)
        restored = digests(dest)
        return {'verified': original == restored, 'files': len(original), 'original_bytes': total, 'archive_bytes': archive.stat().st_size, 'manifest': restored}


from incremental_backup import analyze as engineering_analysis

def run(data):
    """Execute core and independent engineering analyses on a shared scenario."""
    report = base_run(data)
    return {**report, "engineering_analysis": engineering_analysis(data)}
