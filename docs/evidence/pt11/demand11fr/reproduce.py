"""Recompute the eleven studies and three trained artifacts in separate interpreters."""
from concurrent.futures import ThreadPoolExecutor, as_completed
from hashlib import sha256
import os
from pathlib import Path
import subprocess
import sys
from time import monotonic

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
TASKS = {'models':('fit11fr',), 'forecast':('reserve11fx','fit'),
         'weights':('reallocate11fy','fit')}
TASKS.update({k:(k,) for k in ('retarget11gb','reserve11fx','reallocate11fy','demand11fr',
                              'transfer11fv','sources11fs','caution11fw','transfer11fu',
                              'filter11ga','partial11fz','meaning11ft')})


def reproduce(name):
    script,*args = TASKS[name]
    env = dict(os.environ, PYTHONPATH=os.pathsep.join(('src','scripts','tests')),
               PYTHONUTF8='1', OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1',
               OPENBLAS_CORETYPE='Haswell', NPY_DISABLE_CPU_FEATURES='AVX512F')
    start = monotonic()
    raw = subprocess.check_output([sys.executable,'-B','-W','error',
                                   'scripts/'+script+'.py',*args],
                                  env=env,cwd=ROOT,timeout=900)
    if raw != (HERE/(name+'.json')).read_bytes():
        raise ValueError(f'{name} differs: {sha256(raw).hexdigest()}')
    return name,len(raw),round(monotonic()-start,3)


if __name__=='__main__':
    names = sys.argv[1:] or list(TASKS)
    if not set(names)<=TASKS.keys() or len(set(names))!=len(names):
        raise SystemExit('specify unique report names without .json')
    with ThreadPoolExecutor(max_workers=3) as pool:
        for job in as_completed([pool.submit(reproduce,n) for n in names]):
            print(*job.result(),flush=True)
