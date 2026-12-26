"""Rebuild BX-CE reports, checking every non-timing field and original BZ donors."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from time import monotonic

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / 'docs/evidence/pt11'
STUDIES = ('receipt11bx','carve11by','separate11bz','subspace11ca','chain11cb',
           'permutations11cc','support11cd','robust11ce')


def normalized(name, record):
    """Strip only the named measurements, never a pass or quality predicate."""
    if name not in STUDIES:
        raise ValueError('unknown study')
    data = json.loads(json.dumps(record, allow_nan=False))
    if name == 'receipt11bx':
        for report in data.values():
            report.pop('median_cpu_ns')
            for row in report['rows']:
                row.pop('median_cpu_ns')
    if name == 'chain11cb':
        data.pop('seconds')
        for report in data['results'].values():
            for row in report['rows']:
                row.pop('cpu_ns')
                row.pop('inference_ns')
    return json.dumps(data, sort_keys=True, allow_nan=False).encode()


def replay(data, folder, jobs, *, synthetic=False):
    env = dict(os.environ, PYTHONPATH=os.pathsep.join(('src','scripts')), OPENBLAS_NUM_THREADS='1',
               OMP_NUM_THREADS='1', PYTHONUTF8='1')
    for key in ('OPENBLAS_CORETYPE', 'NPY_DISABLE_CPU_FEATURES'):
        env.pop(key, None)
    folder.mkdir(parents=True, exist_ok=False)

    def invoke(name):
        start = monotonic()
        filename = name[:-4]+'.json'
        reference = REFERENCE/name/filename
        destination = folder/filename
        command = [sys.executable, 'scripts/'+name+'.py', '--out', destination]
        if name in STUDIES[:2]:
            command.extend(('--data', data))
        if name == 'subspace11ca':
            command.extend(('--source', folder/'separate.json'))
        run = subprocess.run(command, cwd=ROOT, env=env, capture_output=True, timeout=600)
        if run.returncode or run.stderr:
            raise RuntimeError(f'{name} ({run.returncode}) '+run.stderr.decode()[-1500:])
        raw = destination.read_bytes()
        expected = reference.read_bytes()
        stable = normalized(name, json.loads(raw))
        if stable != normalized(name, json.loads(expected)):
            raise ValueError(f'{name} did not reproduce, inspect {destination}')
        print('match', name, flush=True)
        return dict(study=name, seconds=round(monotonic()-start,3), exact_bytes=raw==expected,
                    stable_sha256=sha256(stable).hexdigest(), sha256=sha256(expected).hexdigest())

    # Avoid interference in the dispatch benchmark. CA reads the newly rebuilt BZ file.
    rows = [] if synthetic else [invoke('receipt11bx')]
    groups = [('separate11bz', 'subspace11ca'), ('permutations11cc',), ('robust11ce',),
              ('support11cd',), ('chain11cb',) if synthetic else ('chain11cb', 'carve11by')]
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        for part in pool.map(lambda group: [invoke(name) for name in group], groups):
            rows.extend(part)
    with (folder/'comparison.json').open('x') as out:
        json.dump(rows, out, indent=2)
        out.write('\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--data', type=Path, default=Path('data'))
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--jobs', type=int, default=1, choices=range(1,6))
    parser.add_argument('--synthetic', action='store_true', help='omit only BX and BY, which need AY data')
    args = parser.parse_args()
    replay(args.data.resolve(), args.out.resolve(), args.jobs, synthetic=args.synthetic)
