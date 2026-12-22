"""Exploratory supervised video lessons on separate PT11AE copies."""
import argparse
from contextlib import redirect_stdout
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import partial
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np

from bridge11af import clips, channels, Projector, initial, predict
from lineage11ae import FRESH, prepare_line, sealed, initial as rebuild
from diagnose11ae import (COUNT, read, require, encode, digest, paid, check, study, expand,
                          extend, apply, DATA)
from challenges11af import draw, text

SEEDS = FRESH[:4]+FRESH[16:20]


def signals(t, x):
    return predict(initial(t.base, x), x, t.stock)[1]


def lesson(t, state, task, projector):
    x, _, y = draw(t, task, 272, 'rgb-teach', True)
    xx, _, yy = draw(t, task, 128, 'rgb-test')
    rng = np.random.default_rng([t.seed, 9051])
    rgb = clips(x[:, 7:], rng)
    test = np.column_stack((xx[:, :7], projector.transform(clips(xx[:, 7:], rng))))
    full = extend(test, signals(t, test), state['paths'])
    examples = dict(numeric=x, video=np.column_stack((x[:, :7], projector.transform(rgb))),
                    still=np.column_stack((x[:, :7], projector.transform(rgb[:, 1:2]))))
    scores = {}
    payments = []
    for mode, inputs in examples.items():
        reply, ids = paid(y)
        after, event = study(state, t.seed, text(t, task), inputs, signals(t, inputs),
                             t.rules, reply, mode='fixed', extra=expand)
        check(ids, event)
        payments.append(digest([ids, y[ids].tolist()]))
        if len(after['paths']) > len(state['paths']):
            out = apply(after['paths'][-1], test, full)
        elif event['link'] is not None:
            out = apply(event['link'], test, full)
        else:
            out = full[:, event['pick']]
        scores[mode] = dict(correct=int(((out >= .5) == yy).sum()),
                            added=len(after['paths']) > len(state['paths']),
                            choice=event['choice'])
    require(len(set(payments)) == 1, 'different examples')
    return dict(task=task, payments=payments[0], **scores)


def run(seed, cache):
    if cache is None:
        with TemporaryDirectory() as name:
            folder = Path(name)
            with redirect_stdout(sys.stderr):
                prepare_line(seed, folder)
            return run(seed, folder)
    i = FRESH.index(seed)
    prior = json.loads((DATA/'block11ae'/f'confirm{i//4}.json').read_text())[i%4]
    with sealed(seed, cache, prior['lineage']) as (live, _, _, _, proof):
        t, _, origin = rebuild(seed, live)
        state = read(cache/str(seed), [seed, 'broad', COUNT, origin], prior['seal'])['state']
        before = digest(state)
        rng = np.random.default_rng([seed, 9050])
        values = rng.uniform(-3, 3, (128, 3))
        projector = Projector(encoder=channels, ridge=.01).fit(clips(values, rng), values)
        tasks = [lesson(t, state, k, projector) for k in range(68, 76)]
        require(digest(state) == before and digest([t.base.state(), t.stock]) == prior['frozen'],
                'original changed')
    require(proof == prior['proof'], 'protection drift')
    return dict(seed=seed, tasks=tasks, proof=proof)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--cache', type=Path)
    parser.add_argument('--workers', type=int, default=2)
    args = parser.parse_args()
    with ProcessPoolExecutor(args.workers) as pool:
        rows = list(pool.map(partial(run, cache=args.cache), SEEDS))
    totals = {m:sum(t[m]['correct'] for row in rows for t in row['tasks'])
              for m in ('numeric', 'video', 'still')}
    print(encode(dict(rows=rows, totals=totals)))
