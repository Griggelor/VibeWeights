"""Reproduce the BO controls and BP–BW studies on the reference CPU environment."""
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
SKIP = frozenset({'ns', 'cpu_ns', 'provider_ns', 'median_cpu_ns', 'cpu_us',
                  'fit_cpu_us', 'median_cpu_us', 'restart_s', 'seconds'})


def stable(obj):
    """Keep weights, routes, quality tests and resource sizes. Timings are descriptive."""
    if isinstance(obj, dict):
        return {k: stable(v) for k, v in obj.items() if k not in SKIP}
    if isinstance(obj, list):
        return [stable(v) for v in obj]
    return obj


def compare(path, reference):
    actual, expected = json.loads(path.read_bytes()), json.loads(reference.read_bytes())
    # BQ includes a timing-dependent predicate alongside two fixed quality tests.
    if path.name == 'lineage.json':
        for report in (actual, expected):
            for d in report['distances'].values():
                d['criteria'].pop('cpu')
    if stable(actual) != stable(expected):
        raise ValueError(f'{path.name} differs from reference after timing normalization')
    return sha256(json.dumps(stable(actual), sort_keys=True).encode()).hexdigest()


def replay(data, folder, jobs):
    env = dict(os.environ, PYTHONPATH='src:scripts', OPENBLAS_NUM_THREADS='1',
               OMP_NUM_THREADS='1', PYTHONUTF8='1')
    for key in ('OPENBLAS_CORETYPE', 'NPY_DISABLE_CPU_FEATURES'):
        env.pop(key, None)
    folder.mkdir(parents=True, exist_ok=False)

    def invoke(script, *args):
        start = monotonic()
        result = subprocess.run([sys.executable, 'scripts/'+script+'.py', *args], cwd=ROOT, env=env,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=600)
        if result.returncode or result.stderr:
            raise RuntimeError(f'{script} ({result.returncode}): '+result.stderr.decode()[-1500:])
        return round(monotonic()-start, 3)

    pocket = folder/'pocket'
    invoke('pocket11bm', '--data', data, '--out', pocket, '--examples')
    media = ('--data', data)
    hearing = (*media, '--model', pocket/'model.vwp')
    # Each chain is sequential. A dependent probe always sees its fresh reference.
    chains = [
        [('siblings11bo', 'inquiry11bo/siblings', hearing),
         ('protect11bo', 'inquiry11bo/protect', hearing),
         ('upgrade11bp', 'upgrade11bp/upgrade', hearing)],
        [('reserve11bp', 'upgrade11bp/reserve', hearing),
         ('reserve11bp', 'upgrade11bp/reserve_int8', (*hearing, '--int8')),
         ('usage11bp', 'upgrade11bp/usage', ()),
         ('language11bp', 'upgrade11bp/usage_language', ())],
        [('lineage11bq', 'lineage11bq/lineage', media),
         ('diagnose11bq', 'lineage11bq/diagnosis', (*media, '--source', folder/'lineage.json'))],
        [('relay11br', 'relay11br/relay', media),
         ('exchange11bs', 'exchange11bs/exchange', media),
         ('exchange11bs', 'exchange11bs/separate', (*media, '--separate')),
         ('team11bw', 'team11bw/team', media)],
        [('routing11bt', 'routing11bt/routing', (*media, '--reference', folder/'lineage.json')),
         ('blocks11bt', 'routing11bt/blocks', (*media, '--source', folder/'routing.json')),
         ('shrink11bu', 'shrink11bu/shrink', (*media, '--reference', folder/'routing.json')),
         ('calibrate11bv', 'calibrate11bv/calibration', (*media, '--reference', folder/'shrink.json'))]]
    chains[2].extend(chains.pop())

    def chain(steps):
        records = []
        for script, stem, args in steps:
            reference = REFERENCE/(stem+'.json')
            path = folder/reference.name
            duration = invoke(script, *args, '--out', path)
            digest = compare(path, reference)
            records.append(dict(name=stem, seconds=duration, normalized_sha256=digest))
            print('match', stem, duration, flush=True)
        return records

    with ThreadPoolExecutor(max_workers=jobs) as pool:
        rows = [r for result in pool.map(chain, chains) for r in result]
    with (folder/'comparison.json').open('x') as out:
        json.dump(rows, out, indent=2)
        out.write('\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--data', type=Path, default=Path('data'))
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--jobs', type=int, default=1, choices=range(1, 5))
    args = parser.parse_args()
    replay(args.data.resolve(), args.out.resolve(), args.jobs)
