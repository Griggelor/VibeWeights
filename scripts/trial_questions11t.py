"""Measure private question choice and separate archive retrieval from learning."""
from collections import Counter
from time import perf_counter

from host11s import batch, clone, hits
from host11t import bank
from inquiry11t import empty, lesson, programs
from lineage11t import compare, digest, main, memory_kib, protected, require
from materials11r import rows
from panels11s import classic, teach
from tasks11t import panel
from vibeweights.course11r import Model
from vibeweights.development11s import loss

MODES = ('diverse', 'no_explore', 'fixed', 'neural', 'disagree', 'random', 'external')
WORLDS = ('floor', 'mirror')
BLOCKS = 12


def exams(seed, w, norm, meanings):
    key = f't/{seed}/exam/{w}'
    result = {'old': classic(seed, norm)}
    for kind in ('separate', 'positive', 'negative', 'ordinary', 'wording'):
        cases = panel(key if kind not in ('ordinary', 'wording') else key+'/'+kind, w, kind,
                      meanings=meanings)
        result[kind] = batch([r for pair in cases for r in pair], norm)
    return result


def score(net, checks):
    return {k: int(hits(net, xy).reshape(-1, 2).all(axis=1).sum()) for k, xy in checks.items()}


def update(net, data):
    for _ in range(2):
        teach(net, data, lr=.001, pair=0.)


def study(seed, w, mode, models, methods, norm):
    net = clone(models[-1], reset=True)
    stats, journal, data = Counter(), empty(), []
    for j in range(BLOCKS+1):
        block, counts, _ = lesson(seed, w, j, mode, models, net, methods, norm, journal)
        stats.update(counts)
        data.append(block)
        update(net, block)
    require(net.step == 26 and len({x for x, _, _ in journal['records']}) ==
            stats['paid'] == 416, 'wrong teaching budget')
    return net, data, dict(counts=stats, receipt=digest([r[:2] for r in journal['records']]))


def follow(seed, models, data, checks, interruption, expected):
    first = min(range(len(models)), key=lambda i: loss(models[i], data[0]))
    learners = dict(retrieved=clone(models[first], reset=True),
                    latest=clone(models[-1], reset=True), fresh=Model(seed))
    tracks = {name: {} for name in (*learners, 'archive', 'frozen')}
    accumulated = [0.]*len(models)
    for j, block in enumerate(data):
        for i, m in enumerate(models):
            accumulated[i] += loss(m, block)
        for net in learners.values():
            update(net, block)
        if j in (1, BLOCKS):
            stage = 'short' if j == 1 else 'end'
            best = min(range(len(models)), key=accumulated.__getitem__)
            for name, net in dict(learners, archive=models[best], frozen=models[first]).items():
                tracks[name][stage] = score(net, checks)
    require(learners['latest'].state() == expected.state(), 'different transcript')
    for name, net in learners.items():
        for j in range(64):
            teach(net, tuple(v[j*32:(j+1)*32] for v in interruption), lr=.001, pair=0.)
        require(net.step == 90, 'wrong interruption length')
        tracks[name]['later'] = score(net, checks)
    for name in ('archive', 'frozen'):
        tracks[name]['later'] = tracks[name]['end'].copy()
    return dict(first=first, last=best, tracks=tracks)


def run(seed, folder):
    costs, worlds = Counter(), {}
    with protected(seed, folder) as (live, spec, past, history, proof):
        models, norm, lessons = bank(seed, live, spec)
        before = [m.state() for m in models]
        methods = programs(live, spec)
        interruption = batch([r for w in ('plus', 'classic') for r in
                              rows(f't/{seed}/break/{w}', w, 'train', 512)], norm)
        for w in WORLDS:
            checks = exams(seed, w, norm, live.pupil.meanings)
            arms = {}
            for mode in MODES:
                t = perf_counter()
                net, data, result = study(seed, w, mode, models, methods, norm)
                costs[mode] += perf_counter()-t
                result.update(score(net, checks))
                arms[mode] = result
                if mode == 'diverse':
                    t = perf_counter()
                    retention = follow(seed, models, data, checks, interruption, net)
                    costs['follow'] += perf_counter()-t
            worlds[w] = dict(arms=arms, **retention)
        require(before == [m.state() for m in models], 'archive changed')
        costs['peak_kib'] = memory_kib()
    return dict(seed=seed, proof=proof, lessons=lessons, worlds=worlds), costs


def contrasts(rows):
    def total(r, m):
        return sum(r['worlds'][w]['arms'][m]['separate'] for w in WORLDS)

    def later(r, m):
        return sum(r['worlds'][w]['tracks'][m]['later']['separate'] for w in WORLDS)

    scores = {'diverse-'+m: compare(rows, lambda r: total(r, 'diverse')-total(r, m))
              for m in MODES[1:]}
    scores.update({'retrieved-'+m: compare(rows, lambda r: later(r, 'retrieved')-later(r, m))
                   for m in ('archive', 'frozen', 'latest', 'fresh')})
    return scores


if __name__ == '__main__':
    main(run, contrasts)
