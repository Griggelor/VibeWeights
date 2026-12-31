"""Fail before upload if the Windows workflow invoked a previous kit builder."""
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[4]
REQUIRED = {
    'scripts/select11ku.py', 'scripts/live11ko.py', 'scripts/transfer11kn.py',
    'scripts/holdout11ks.py', 'scripts/strategy11kr.py',
    'tests/test_select11ku.py', 'tests/test_guard11ko.py', 'tests/test_holdout11ks.py',
    'docs/evidence/pt11/lease11kk/demo_ku.py', 'docs/evidence/pt11/lease11kk/kr.json',
    'docs/evidence/pt11/utility11jy/kd_fit.json', 'Test.cmd','selftest.py',
}


def check(path):
    with ZipFile(path) as kit:
        manifest = json.loads(kit.read('manifest.json'))
        if (len(kit.namelist()) != len(manifest)+1 or
                set(kit.namelist()) != set(manifest)|{'manifest.json'} or not REQUIRED <= set(manifest)):
            raise ValueError('incomplete KU kit or earlier builder')
        for name,digest in manifest.items():
            data = kit.read(name)
            if sha256(data).hexdigest()!=digest:
                raise ValueError('kit content mismatch')
            if name.startswith(('src/','scripts/','tests/','docs/')):
                expected = (ROOT/name).read_bytes().replace(b'\r\n',b'\n')
                if data != expected:
                    raise ValueError('outdated source in kit')
        if b'test_select11ku' not in kit.read('selftest.py'):
            raise ValueError('missing KU self-test')
    print('PT11KU kit verified',len(manifest)+1,sha256(path.read_bytes()).hexdigest())


if __name__ == '__main__':
    check(Path(sys.argv[1]))
