"""Rebuild seven CPU reports and the FP calculation in separate processes. No network or donor needed."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import os
from pathlib import Path
import subprocess
import sys
from time import monotonic

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
TASKS = ('outcome11fk','adapt11fl','clarify11fm','value11fn','local11fn2','anchor11fo','combine','credit11fq')


def replay(pair):
    task, seed = pair
    start = monotonic()
    env = dict(os.environ, PYTHONPATH=os.pathsep.join(('src','scripts','tests')),
               PYTHONUTF8='1', PYTHONHASHSEED=str(seed), OPENBLAS_NUM_THREADS='1',
               OMP_NUM_THREADS='1', OPENBLAS_CORETYPE='Haswell', NPY_DISABLE_CPU_FEATURES='AVX512F')
    cmd = [sys.executable,'-B','-W','error','scripts/'+task+'.py']
    if task == 'combine':
        cmd[-1] = str(HERE/'combine.py')
    if task == 'local11fn2':
        cmd[-1] = 'scripts/native11fn2.py'
        cmd.append('local')
    data = subprocess.run(cmd, check=True, stdout=subprocess.PIPE, timeout=600, env=env, cwd=ROOT).stdout
    if data != (HERE/(task+'.json')).read_bytes():
        raise ValueError((task, seed, sha256(data).hexdigest()))
    print(task, seed, len(data), round(monotonic()-start,3), 'OK', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repeat', action='store_true', help='also run with a second hash seed')
    args = parser.parse_args()
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(replay, [(task,seed) for seed in ((10,122) if args.repeat else (10,)) for task in TASKS]))
