"""Private state access after interference and parameter reversion diagnostics."""
from random import Random
from time import perf_counter

import numpy as np

from host11s import batch, clone, hits
from host11t import bank
from inquiry11t import programs
from lineage11t import compare, main, memory_kib, protected, require
from materials11r import rows
from panels11s import teach
from tasks11r import _sample, partition
from tasks11s import truth
from trial_questions11t import WORLDS, exams, loss, score, study, update


def cues(seed, w, norm):
    rng = Random(f't/{seed}/cue/{w}')
    records = {}
    for _ in range(10000):
        x = _sample(rng)
        if partition(x) == 'stream':
            records[x] = truth(x, w)
        if len(records) == 64:
            return batch(list(records.items()), norm)
    raise RuntimeError('missing context')


def revert(net, origin, target):
    groups = {'projection': {'projection'}, 'hidden': {'w1', 'w2', 'b1', 'b2'}}
    groups['output'] = set(net.params)-set.union(*groups.values())
    groups['all'] = set(net.params)
    scores = {}
    for name, keys in groups.items():
        probe = clone(net, reset=True)
        for k in keys:
            probe.params[k][:] = origin.params[k]
        if name == 'all':
            require(np.array_equal(probe.predict(target[0]), origin.predict(target[0])),
                    'incomplete reversal')
        scores[name] = int(hits(probe, target).reshape(-1, 2).all(axis=1).sum())
    return scores


def recall(models, recent, private, hint, old_hint, checks):
    result = {}
    for name, group in [('without', models+[recent]), ('with', models+[recent, private])]:
        picks = []
        for examples in (hint, old_hint):
            picks.append(min(range(len(group)), key=lambda i: loss(group[i], examples)))
        now = score(group[picks[0]], checks)
        now['old_context'] = int(hits(group[picks[1]], checks['old']).reshape(-1, 2).all(axis=1).sum())
        result[name] = dict(picks=picks, **now)
    return result


def run(seed, folder):
    costs, worlds = {}, {}
    with protected(seed, folder) as (live, spec, past, history, proof):
        models, norm, lessons = bank(seed, live, spec)
        before = [m.state() for m in models]
        interruption = batch([r for w in ('plus', 'classic') for r in
                              rows(f't/{seed}/break/{w}', w, 'train', 512)], norm)
        for w in WORLDS:
            t = perf_counter()
            _, blocks, result = study(seed, w, 'diverse', models, programs(live, spec), norm)
            first = min(range(len(models)), key=lambda i: loss(models[i], blocks[0]))
            private = clone(models[first], reset=True)
            for block in blocks:
                update(private, block)
            saved = private.state()
            recent = clone(private)
            for j in range(64):
                teach(recent, tuple(v[j*32:(j+1)*32] for v in interruption), lr=.001, pair=0.)
            hint, old = cues(seed, w, norm), cues(seed, 'classic', norm)
            checks = exams(f'reentry/{seed}', w, norm, live.pupil.meanings)
            arms = {str(n): recall(models, recent, private, tuple(v[:n] for v in hint),
                                   tuple(v[:n] for v in old), checks) for n in (8, 64)}
            worlds[w] = dict(first=first, receipt=result['receipt'], arms=arms,
                             current=score(recent, checks), private=score(private, checks),
                             revert=revert(private, models[first], checks['separate']))
            require(saved == private.state(), 'private copy changed')
            costs[w] = perf_counter()-t
        require(before == [m.state() for m in models], 'archive changed')
        costs['peak_kib'] = memory_kib()
    return dict(seed=seed, lessons=lessons, proof=proof, worlds=worlds), costs


def contrasts(rows):
    def delta(r, n, k):
        arms = [r['worlds'][w]['arms'][n] for w in WORLDS]
        return sum(a['with'][k]-a['without'][k] for a in arms)
    return {f'access-{n}-{k}': compare(rows, lambda r: delta(r, n, k))
            for n in ('8', '64') for k in ('separate', 'old_context')}


if __name__ == '__main__':
    main(run, contrasts)
