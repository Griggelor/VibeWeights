"""Re-run the published laboratory paths and compare without editing any evidence."""
from concurrent.futures import ThreadPoolExecutor, as_completed
from hashlib import sha256
import os
from pathlib import Path
import subprocess
import sys
from time import monotonic

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
TASKS = {
    'is': ('source11is',), 'iu': ('query11iu',), 'iu_check': ('check11iu',),
    'iv': ('joint11iv',), 'iw': ('scarce11iw',), 'iw_extra': ('scarce11iw','--followup'),
    'ix': ('live11ix',), 'iz': ('crowd11iz',), 'iy': ('ink11iy',), 'ja': ('orient11ja',)
}


def check(name,raw):
    if (HERE/(name+'.json')).read_bytes()!=raw:
        raise ValueError(f'{name} differs, got {sha256(raw).hexdigest()}')


def run(name):
    script,*args = TASKS[name]
    path = (REPO/'scripts')/(script+'.py')
    env = dict(os.environ,PYTHONPATH=os.pathsep.join(('src','scripts','tests')),
               PYTHONUTF8='1',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
    start = monotonic()
    raw = subprocess.check_output([sys.executable,'-B','-W','error',str(path),*args],
                                  env=env,cwd=REPO,timeout=1200)
    check(name,raw)
    return name,len(raw),round(monotonic()-start,3)


if __name__=='__main__':
    tests = sys.argv[1:] or list(TASKS)
    if not set(tests)<=TASKS.keys() or len(set(tests))!=len(tests):
        raise SystemExit('specify unique task names')
    with ThreadPoolExecutor(max_workers=2) as pool:
        for future in as_completed([pool.submit(run,n) for n in tests]):
            print(*future.result(),flush=True)
