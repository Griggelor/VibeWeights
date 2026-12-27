"""Rebuild all local EO inputs, compare to the native job and check earlier controls."""
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter

ARCHIVE = Path(__file__).resolve().parent
PROJECT = ARCHIVE.parents[3]
ENV = dict(os.environ, PYTHONPATH=os.pathsep.join(('src','scripts')), PYTHONUTF8='1',
           OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1', OPENBLAS_CORETYPE='Haswell',
           NPY_DISABLE_CPU_FEATURES='AVX512F')


def execute(script, *args, repeat=False):
    begin = perf_counter()
    p = subprocess.run([sys.executable, '-W', 'error', 'scripts/'+script+'.py', *args],
                       env=dict(ENV, PYTHONHASHSEED='122' if repeat else '10'), cwd=PROJECT,
                       stdout=subprocess.PIPE, check=True, timeout=180)
    print(script, args[0] if args else '', round(perf_counter()-begin, 3), flush=True)
    return p.stdout


def same(data, name):
    if data != (ARCHIVE/name).read_bytes():
        raise ArithmeticError('different local result for '+name)


def replay(work):
    host = work/'host'
    host.mkdir()
    for step in ('curriculum11dg','context11dk','compare11dr','remedy11dt',
                 'study11du','refer11dz','route11eb','contexts11eh'):
        execute(step, 'fit', '--out', host)
    def pins():
        return {p.name: sha256(p.read_bytes()).hexdigest() for p in host.iterdir() if p.is_file()}
    before = pins()
    for panel in ('ek','next'):
        root = work/panel
        execute('lesson11ek', '--panel', panel, '--out', root)
        exam = work/'exam'
        (root/'exam.json').rename(exam)
        args = ('--out', root, '--front', work/'absent')
        execute('ask11ek', 'train', *args, '--follow')
        (root/'teacher.json').unlink()
        execute('grow11eo', 'train', '--out', root, '--pool', root/'pool.json')
        (root/'pool.json').unlink()
        exam.rename(root/'exam.json')
        for mode in ('run','replay'):
            execute('ask11ek', mode, *args, '--host', host, repeat=mode == 'replay')
            execute('grow11eo', mode, '--out', root, '--host', host, repeat=mode == 'replay')
        original = json.loads((ARCHIVE/(panel+'.json')).read_bytes())
        original['donor'] = None
        for arms in original['budgets'].values():
            del arms['native'], arms['shuffled']
        if json.loads((root/'inquiry.json').read_bytes()) != original:
            raise ArithmeticError('local inquiry disagrees with native job controls')
        same((root/'growth-result.json').read_bytes(), 'growth-'+panel+'.json')
    for script in ('council11el','durable11en'):
        for repeat in (False, True):
            same(execute(script, repeat=repeat), script+'.json')
    for mode in ('run','replay'):
        execute('places11em', mode, '--out', host, repeat=mode == 'replay')
    same((host/'places11em.json').read_bytes(), 'places11em.json')
    after = pins()
    if any(after.get(name) != h for name, h in before.items()):
        raise ArithmeticError('host input changed')
    print(len(before), 'unchanged host inputs. Five local reports and 576 local inquiry runs match.')


if __name__ == '__main__':
    with TemporaryDirectory() as root:
        replay(Path(root))
