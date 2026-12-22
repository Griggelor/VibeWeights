"""Private host for 16 historical and 16 new full PT11M through P lines."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager
from functools import partial
import json
from pathlib import Path
import sys
from time import perf_counter

from lineage11q import DATA, build, sealed, require, digest, encode
from trial_curriculum11n import memory_kib

GROUPS = (range(12521, 12537), range(13521, 13537))
SEEDS = [s for group in GROUPS for s in group]


def rebuild(seed, folder):
    from lineage11ab import rebuild as previous
    if seed in GROUPS[0]:
        row = previous(seed, folder)
        prior = json.loads((DATA/'lineage11ab.json').read_text(encoding='utf-8'))[16+seed-12521]
        require(json.loads(encode(row)) == prior, 'PT11AB lineage mismatch')
        return row
    require(seed in GROUPS[1], 'unknown line')
    return dict(trial=seed, **build(seed, folder, root_seed=13101+seed-13521))


@contextmanager
def protected(seed, folder):
    row = json.loads((DATA/'lineage11ac.json').read_text(encoding='utf-8'))[SEEDS.index(seed)]
    require(row['trial'] == seed, 'wrong line')
    with sealed(row['seed'], folder, row) as result:
        yield result


def compare(rows, delta):
    results = []
    require([r['seed'] for r in rows] == SEEDS, 'unpaired lines')
    for group in GROUPS:
        ds = [delta(r) for r in rows if r['seed'] in group]
        wins = sum(d > 0 for d in ds)
        results.append(dict(delta=sum(ds), wins=wins, ties=ds.count(0),
                            passed=sum(ds) > 0 and wins >= 9))
    return results


def main(job, summarize=None):
    parser = argparse.ArgumentParser()
    parser.add_argument('folder', type=Path)
    parser.add_argument('--workers', type=int, default=2)
    args = parser.parse_args()
    if not summarize:
        args.folder.mkdir(parents=True, exist_ok=False)
    start = perf_counter()
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        results = list(pool.map(partial(job, folder=args.folder), SEEDS))
    times = dict(workers=args.workers, seconds=perf_counter()-start)
    if summarize:
        rows, costs = zip(*results)
        times['costs'] = costs
        print(encode(dict(rows=rows, comparisons=summarize(rows))))
    else:
        for field in ('base', 'deep', 'parent', 'journal', 'seal'):
            require(len({r[field] for r in results}) == len(SEEDS), 'duplicate parent')
        print(encode(results))
    print(encode(times), file=sys.stderr)


if __name__ == '__main__':
    main(rebuild)
