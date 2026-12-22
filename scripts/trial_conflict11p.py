"""When different rules explain different pieces of a confirmed history."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path

from trial_review11p import (Law, SEEDS, ambiguous, assess, compare, digest, encode,
                            panel, protected, require, run_questions)


def run(seed, folder, parents=None, records=None):
    fresh = seed+80
    outcomes = {}
    with protected(seed, folder, parents, records) as (live, active, previous, proof):
        model = live.open.model
        for tag in ('plus', 'scale'):
            teacher = Law(tag)
            examples = ambiguous(fresh, model, teacher)
            pair = {key: run_questions(fresh, proof['parent'], model, teacher, examples, option)
                    for key, option in [('isolated', True), ('sequence', 'sequence')]}
            cases = panel(fresh, tag)
            trials = {}
            for key, (worlds, pick, record) in pair.items():
                trials[key] = dict(record, test=assess(worlds, pick, cases))
            first = trials['isolated']['trigger']
            second = trials['sequence']['trigger']
            require(first is None or (second is not None and second <= first), 'late detection')
            outcomes[tag] = dict(train=digest(examples), exam=digest(cases), **trials)
    return dict(seed=seed, fresh=fresh, proof=proof, worlds=outcomes)


def report(rows):
    require([r['seed'] for r in rows] == SEEDS, 'incomplete trial')
    def score(row, mode):
        return sum(w[mode]['test'][k][1] for w in row['worlds'].values() for k in ('flip', 'stable'))
    comparisons = compare(rows, lambda r: score(r, 'sequence')-score(r, 'isolated'))
    return dict(protocol='pt11p-conflict-v1', comparisons=comparisons, rows=rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('folder', type=Path)
    parser.add_argument('--parents', type=Path)
    parser.add_argument('--records', type=Path)
    parser.add_argument('--workers', type=int, default=2)
    args = parser.parse_args()
    job = partial(run, folder=args.folder, parents=args.parents, records=args.records)
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        print(encode(report(list(pool.map(job, SEEDS)))))
