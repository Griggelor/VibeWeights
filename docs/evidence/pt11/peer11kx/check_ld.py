"""Validate the finished archive against the old kit and a separate LD inventory."""
import ast
from hashlib import sha256
import json
from pathlib import Path
import runpy
import sys
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[4]
OLD = ROOT/'docs/evidence/pt11/lease11kk'
# Sorted member names of the published KU archive, joined with LF, no trailing LF.
KU_NAMES = '9df56909726fddfa10394a03e62f278a709dd377d4b297a7793b5582051cc700'
ADDITIONS = {
    'scripts/peers11kx.py', 'scripts/query11kz.py', 'scripts/sparse11la.py', 'scripts/select11lb.py',
    'src/vibeweights/peers11kx.py', 'src/vibeweights/query11kz.py', 'src/vibeweights/sparse11la.py',
    'tests/test_peers11kx.py', 'tests/test_query11kz.py', 'tests/test_sparse11la.py',
    'tests/test_select11lb.py', 'docs/evidence/pt11/lease11kk/kk.json',
    'docs/evidence/pt11/lease11kk/ks.json',
}


def check(path):
    previous = runpy.run_path(str(OLD/'package_ku.py'))['contents']()
    if sha256('\n'.join(sorted(previous)).encode()).hexdigest() != KU_NAMES:
        raise ValueError('historical KU inventory changed')
    generated = runpy.run_path(str(Path(__file__).with_name('package_ld.py')))['contents']()
    required = set(previous) | ADDITIONS
    with ZipFile(path) as kit:
        if kit.namelist() != sorted(required) or kit.testzip() is not None:
            raise ValueError('incomplete or unexpected LD inventory')
        digests = {}
        methods = set()
        for name in sorted(required-{'manifest.json'}):
            data = kit.read(name)
            if name in ('README.md','selftest.py'):
                expected = generated[name]
            elif name in ADDITIONS:
                expected = (ROOT/name).read_bytes().replace(b'\r\n', b'\n')
            else:
                expected = previous[name]
            if data != expected:
                raise ValueError(f'outdated LD content {name}')
            if name.startswith('tests/'):
                methods.update(f'{Path(name).stem}.{c.name}.{m.name}'
                               for c in ast.walk(ast.parse(data)) if isinstance(c,ast.ClassDef)
                               for m in c.body if isinstance(m,ast.FunctionDef) and m.name.startswith('test'))
            digests[name] = sha256(data).hexdigest()
        if kit.read('manifest.json') != json.dumps(digests,sort_keys=True,indent=2).encode()+b'\n':
            raise ValueError('invalid LD manifest')
        script = ast.parse(kit.read('selftest.py'))
        inventory, = [ast.literal_eval(node.value) for node in script.body
                      if isinstance(node,ast.Assign) and isinstance(node.targets[0],ast.Name)
                      and node.targets[0].id == 'expected']
        if (set(inventory) != {Path(n).stem for n in required if n.startswith('tests/')}
                or methods != {m for group in inventory.values() for m in group}):
            raise ValueError('missing LD self-test')
    print('PT11LD kit verified',len(required),'files',len(methods),'declared tests',
          sha256(path.read_bytes()).hexdigest())


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('usage: check_ld.py KIT.zip')
    check(Path(sys.argv[1]))
