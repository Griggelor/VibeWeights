"""Reconcile the LI payload against LD and checked-out sources, including the demo."""
import ast
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import runpy
import sys
from zipfile import ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[4]
# Sorted member names of the published LD archive, joined with LF, no trailing LF.
LD_NAMES = '4465ea6beb9e534ecf64d17e8cbe5076f32c9115102da7f3d4ef556d927905f9'
ADDITIONS = {
    'scripts/cumulative11le.py', 'scripts/prior11lg.py', 'scripts/compact11lh.py',
    'src/vibeweights/cumulative11le.py', 'src/vibeweights/prior11lg.py',
    'src/vibeweights/compact11lh.py', 'tests/test_cumulative11le.py',
    'tests/test_prior11lg.py', 'tests/test_compact11lh.py',
    'docs/evidence/pt11/peer11kx/demo_li.py',
}


def expected_files():
    files = runpy.run_path(str(Path(__file__).with_name('package_ld.py')))['contents']()
    if sha256('\n'.join(sorted(files)).encode()).hexdigest() != LD_NAMES:
        raise ValueError('historical LD inventory changed')
    for name in ADDITIONS:
        files[name] = (ROOT/name).read_bytes().replace(b'\r\n',b'\n')
    generated = runpy.run_path(str(Path(__file__).with_name('package_li.py')))['contents']()
    for name in ('README.md','selftest.py'):
        files[name] = generated[name]
    del files['manifest.json']
    digests = {name:sha256(data).hexdigest() for name,data in files.items()}
    files['manifest.json'] = json.dumps(digests,sort_keys=True,indent=2).encode()+b'\n'
    return files


def check(path):
    expected = expected_files()
    rebuilt = BytesIO()
    methods = set()
    with ZipFile(path) as kit, ZipFile(rebuilt,'w') as archive:
        if kit.namelist() != sorted(expected):
            raise ValueError('incomplete or unexpected LI inventory')
        for name in sorted(expected):
            data = expected[name]
            if kit.getinfo(name).file_size != len(data) or kit.read(name) != data:
                raise ValueError(f'outdated LI content {name}')
            if name.startswith('tests/'):
                methods.update(f'{Path(name).stem}.{c.name}.{m.name}'
                               for c in ast.walk(ast.parse(data)) if isinstance(c,ast.ClassDef)
                               for m in c.body if isinstance(m,ast.FunctionDef) and m.name.startswith('test'))
            info = ZipInfo(name, (2026,12,31,0,0,0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data)
        source = kit.read('selftest.py')
        declared, = [ast.literal_eval(node.value) for node in ast.parse(source).body
                     if isinstance(node,ast.Assign) and isinstance(node.targets[0],ast.Name)
                     and node.targets[0].id == 'expected']
        if (set(declared) != {Path(n).stem for n in expected if n.startswith('tests/')}
                or methods != {m for group in declared.values() for m in group}
                or b'docs/evidence/pt11/peer11kx/demo_li.py' not in source):
            raise ValueError('missing LI tests or demo')
    raw = path.read_bytes()
    if rebuilt.getvalue() != raw:
        raise ValueError('noncanonical LI archive or unexpected extra bytes')
    print('PT11LI kit verified',len(expected),'files',len(methods),'declared tests',
          sha256(raw).hexdigest())


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('usage: check_li.py KIT.zip')
    check(Path(sys.argv[1]))
