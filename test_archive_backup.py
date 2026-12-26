from archive_backup import backup, restore
from tempfile import TemporaryDirectory
from pathlib import Path
import zipfile
with TemporaryDirectory() as d:
    p = Path(d)
    (p / 'source').mkdir()
    (p / 'source/a.txt').write_text('backup')
    backup(p / 'source', p / 'backup.zip')
    restore(p / 'backup.zip', p / 'out')
    assert (p / 'out/a.txt').read_text() == 'backup'
    with zipfile.ZipFile(p / 'bad.zip', 'w') as z:
        z.writestr('../bad', 'bad')
    try:
        restore(p / 'bad.zip', p / 'new')
    except ValueError:
        pass
    else:
        raise AssertionError('Unsafe path accepted')
print('2 checks passed')
