import argparse
import zipfile
from pathlib import Path
import shutil

def backup(source, archive):
    source, archive = (Path(source).resolve(), Path(archive).resolve())
    if archive.is_relative_to(source):
        raise ValueError('Backup must be outside source')
    with zipfile.ZipFile(archive, 'x', zipfile.ZIP_DEFLATED) as z:
        for p in sorted(source.rglob('*')):
            if p.is_file() and (not p.is_symlink()):
                z.write(p, p.relative_to(source).as_posix())

def restore(archive, destination):
    destination = Path(destination).resolve()
    if destination.exists():
        raise FileExistsError('Restore to a new directory')
    with zipfile.ZipFile(archive) as z:
        for item in z.infolist():
            target = (destination / item.filename).resolve()
            if not target.is_relative_to(destination):
                raise ValueError('Unsafe archive path')
        destination.mkdir(parents=True)
        for item in z.infolist():
            target = destination / item.filename
            if item.is_dir():
                target.mkdir(parents=True, exist_ok=True)
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            with z.open(item) as inp, target.open('xb') as out:
                shutil.copyfileobj(inp, out)
if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('action', choices=['backup', 'restore'])
    p.add_argument('source')
    p.add_argument('destination')
    a = p.parse_args()
    (backup if a.action == 'backup' else restore)(a.source, a.destination)
    print('Finished')
