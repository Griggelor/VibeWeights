"""Private inherited heads, plus common panels and host-side reporting."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path
import sys
from time import perf_counter

from heads11q import continue_heads
from lineage11q import protected, require, encode, digest, SEEDS
from tasks11q import batch, render, parse, truth
from trial_curriculum11n import memory_kib

ORDER = ('classic', 'plus', 'bounce', 'cap')


def panel(seed, split, n):
    return {w: batch(f'{seed}/{w}/{split}', w, split, n) for w in ORDER}


def language(near, meanings):
    verbs = {sign: sorted(w for w, v in meanings.items() if sign == v)[0] for sign in (-1, 1)}
    count = 0
    for rows in near.values():
        for x, _ in rows:
            for alt in (False, True):
                text = render(x, verbs[x[3]], alt)
                require(parse(text, meanings) == x, 'text drift')
                require(parse(render(x, 'unbelegt', alt), meanings) is None, 'unlicensed word')
                count += 1
    return count


def witnesses():
    # Identical on all PT11P inputs yet opposite decisions under a new boundary.
    for world, goal in (('bounce', 14), ('cap', 9)):
        xs = [(12, 8, 8, 1, 2, limit, goal) for limit in (6, 14)]
        require(len({truth(x, world) for x in xs}) == 2, 'missing boundary witness')


def run(seed, folder):
    witnesses()
    train, near = panel(seed, 'train', 768), panel(seed, 'near', 256)
    with protected(seed, folder) as (live, spec, past, old, proof):
        forms = language(near, live.pupil.meanings)
        t = perf_counter()
        result = continue_heads(live, past, old, train, near)
        elapsed = perf_counter()-t
    return dict(seed=seed, proof=proof, forms=forms, unknown_rejected=forms,
                lessons=digest(train), **result), dict(heads=elapsed, peak_kib=memory_kib())


def main(job, summarize=None):
    parser = argparse.ArgumentParser()
    parser.add_argument('folder', type=Path)
    parser.add_argument('--workers', type=int, default=2)
    args = parser.parse_args()
    start = perf_counter()
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        rows, costs = zip(*pool.map(partial(job, folder=args.folder), SEEDS))
    print(encode(dict(workers=args.workers, seconds=perf_counter()-start, costs=costs)), file=sys.stderr)
    print(encode(dict(rows=rows, comparisons=summarize(rows) if summarize else {})))


if __name__ == '__main__':
    main(run)
