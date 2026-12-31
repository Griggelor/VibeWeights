"""Verify the frozen JY–KJ inventory and optionally recompute the experiments."""
from argparse import ArgumentParser
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
SOURCES = ('jy', 'jz', 'ka', 'kb', 'kc', 'kd', 'ke', 'kf', 'kg', 'ki', 'kj')
EXPECTED = {
    'verify.py', 'regression.txt', 'package_kc.py', 'package_kh.py', 'demo_kh.py',
    'diagnose_ki.py', 'kd_fit.json',
    *(f'{name}.json' for name in SOURCES),
    *(f'verify_{name}.py' for name in SOURCES),
    *(f'report_{name}.py' for name in SOURCES if name not in ('jz', 'ki')),
    *(f'{name}_{panel}.json' for name in ('kb', 'ke') for panel in ('fashion', 'kmnist')),
}


def inventory(root):
    actual = {p.name for p in root.iterdir() if p.name not in ('index.json', '__pycache__')}
    if actual != EXPECTED:
        raise ValueError(f'unexpected or missing files: {sorted(actual ^ EXPECTED)}')
    result = {}
    for name in sorted(EXPECTED):
        p = root/name
        if not p.is_file() or p.is_symlink():
            raise ValueError('expected regular archive member')
        data = p.read_bytes()
        result[name] = dict(bytes=len(data), sha256=sha256(data).hexdigest())
    return json.dumps(dict(schema='vw-inventory-jy-1', files=result),
                      indent=2, sort_keys=True).encode()+b'\n'


def verify(root):
    index = root/'index.json'
    if index.is_symlink() or index.read_bytes() != inventory(root):
        raise ValueError('inventory mismatch')
    for key in ('jy', 'kd', 'kg', 'ki', 'kj'):
        study = json.loads((root/(key+'.json')).read_bytes())
        deps = {'data':'jz'}
        if key != 'jy':
            deps['fit'] = 'kd_fit'
        if key in ('ki', 'kj'):
            deps['kg'] = 'kg'
        if study['published'] != 0 or any(
                study[field] != sha256((root/(name+'.json')).read_bytes()).hexdigest()
                for field, name in deps.items()):
            raise ValueError('unbound study or unexpected activation')


def run(name, *args):
    env = dict(os.environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1')
    subprocess.run([sys.executable, '-I', '-B', '-W', 'error', HERE/f'verify_{name}.py', *args],
                   env=env, check=True)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--local', action='store_true', help='reconstruct both UCI studies')
    for name in ('text', 'fashion', 'kmnist'):
        parser.add_argument('--'+name, type=Path, help='directory of pinned original files')
    args = parser.parse_args()
    verify(HERE)
    print('JY–KJ archive verified,', len(EXPECTED), 'members plus index', flush=True)
    for code in ('kb', 'ke'):
        if args.local:
            run(code, HERE/(code+'.json'))
        for label in ('fashion', 'kmnist'):
            folder = getattr(args, label)
            if folder is not None:
                run(code, HERE/f'{code}_{label}.json', folder)
    if args.text is not None:
        for code in ('jz', 'jy', 'ka', 'kc', 'kd', 'kf', 'kg', 'ki', 'kj'):
            record = HERE/(code+'.json')
            if code == 'kd':
                run(code, HERE/'kd_fit.json', args.text, record)
            elif code in ('kc','kf'):
                run(code, args.text, record)
            else:
                run(code, record, args.text)
