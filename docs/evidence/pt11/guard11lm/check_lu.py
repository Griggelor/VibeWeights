"""Audit canonical packaging and complete test names independently of the builder."""
import ast
from hashlib import sha256
import json
from pathlib import Path
import runpy
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]


def check(path):
    previous = runpy.run_path(str(HERE.parent/'peer11kx'/'check_li.py'))['expected_files']()
    paths = {f'{folder}{module}.py' for folder in ('src/vibeweights/', 'tests/test_')
             for module in ('retention11lm','upgrades11lo','compact11lp','ledger11ls','admit11lt')}
    paths.update('docs/evidence/pt11/guard11lm/'+demo for demo in ('demo_lr.py','demo_lu.py'))
    paths.add('scripts/compact11lp.py')
    with ZipFile(path) as z:
        if z.namelist()!=sorted(set(previous)|paths) or len(z.namelist())!=110 or z.testzip():
            raise ValueError('LU inventory')
        files = {name:z.read(name) for name in z.namelist()}
    if json.loads(files.pop('manifest.json'))!={k:sha256(v).hexdigest() for k,v in files.items()}:
        raise ValueError('LU manifest')
    methods = {}
    for name,value in files.items():
        if name in ('README.md','selftest.py'):
            continue
        source = previous[name] if name in previous else (ROOT/name).read_bytes().replace(b'\r\n',b'\n')
        if value!=source:
            raise ValueError(name)
        if name.startswith('tests/'):
            stem = Path(name).stem
            methods[stem] = sorted(f'{stem}.{c.name}.{m.name}' for c in ast.parse(source).body
                                   if isinstance(c,ast.ClassDef) for m in c.body
                                   if isinstance(m,ast.FunctionDef) and m.name.startswith('test'))
    code = files['selftest.py']
    declared, = [ast.literal_eval(node.value) for node in ast.parse(code).body
                 if isinstance(node,ast.Assign) and isinstance(node.targets[0],ast.Name)
                 and node.targets[0].id=='expected']
    if (declared!=methods or sum(map(len,methods.values()))!=291 or
            any(b'demo_'+key+b'.py' not in code for key in (b'li',b'lr',b'lu'))):
        raise ValueError('tests or demos')
    print('LU OK',len(files)+1,'files',len(methods),'modules',sha256(path.read_bytes()).hexdigest())


if __name__ == '__main__':
    check(Path(sys.argv[1]))
