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
MODULES = ('horizon11gg','adapt11gn','syllabus11gk','partial11gg2',
           'cross11go','advice11gf','specialists11gh','journal11gi',
           'branches11gj','adapt11gl','fused11gm')
TASKS = {name:(name,) for name in MODULES}
TASKS.update(repeat11gm=('repeat_gm',),repeat11gg=('horizon11gg','--repeat'),repeat11go=('cross11go','--repeat'))


def check(name,raw):
    if (HERE/(name+'.json')).read_bytes()!=raw:
        raise ValueError(f'{name} differs, got {sha256(raw).hexdigest()}')


def run(name):
    script,*args = TASKS[name]
    path = (HERE if script=='repeat_gm' else REPO/'scripts')/(script+'.py')
    env = dict(os.environ,PYTHONPATH=os.pathsep.join(('src','scripts','tests')),
               PYTHONUTF8='1',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',
               OPENBLAS_CORETYPE='Haswell',NPY_DISABLE_CPU_FEATURES='AVX512F')
    start = monotonic()
    raw = subprocess.check_output([sys.executable,'-B','-W','error',str(path),*args],
                                  env=env,cwd=REPO,timeout=900)
    check(name,raw)
    return name,len(raw),round(monotonic()-start,3)


if __name__=='__main__':
    tests = sys.argv[1:] or list(TASKS)
    if not set(tests)<=TASKS.keys() or len(set(tests))!=len(tests):
        raise SystemExit('specify unique task names')
    with ThreadPoolExecutor(max_workers=4) as pool:
        for future in as_completed([pool.submit(run,n) for n in tests]):
            print(*future.result(),flush=True)
