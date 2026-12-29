"""Re-run the published laboratory paths and compare without editing any evidence."""
from concurrent.futures import ThreadPoolExecutor, as_completed
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from time import monotonic

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
TASKS = {'bridge11ge': ('bridge11ge',), 'choice11gc': ('choice11gc',),
         'pool11gc': ('pool11gc',), 'training11gc': ('choice11gc','fit'),
         'trace11gc': ('trace_gc',), 'transfer11ge': ('transfer11ge',),
         'local11gd': ('local11gd',), 'model11gd': ('local11gd','--model')}


def check(name,raw):
    if (HERE/(name+'.json')).read_bytes()!=raw:
        raise ValueError(f'{name} differs, got {sha256(raw).hexdigest()}')


def run(name):
    script,*args = TASKS[name]
    path = (HERE if script=='trace_gc' else REPO/'scripts')/(script+'.py')
    env = dict(os.environ,PYTHONPATH=os.pathsep.join(('src','scripts','tests')),
               PYTHONUTF8='1',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',
               OPENBLAS_CORETYPE='Haswell',NPY_DISABLE_CPU_FEATURES='AVX512F')
    start = monotonic()
    raw = subprocess.check_output([sys.executable,'-B','-W','error',str(path),*args],
                                  env=env,cwd=REPO,timeout=900)
    check(name,raw)
    if name=='training11gc':
        head = dict(schema='vw-gc-heads-1',heads=json.loads(raw)['heads'])
        check('model11gc',json.dumps(head,sort_keys=True,separators=(',',':')).encode()+b'\n')
    return name,len(raw),round(monotonic()-start,3)


if __name__=='__main__':
    tests = sys.argv[1:] or list(TASKS)
    if not set(tests)<=TASKS.keys() or len(set(tests))!=len(tests):
        raise SystemExit('specify unique task names')
    with ThreadPoolExecutor(max_workers=3) as pool:
        for future in as_completed([pool.submit(run,n) for n in tests]):
            print(*future.result(),flush=True)
