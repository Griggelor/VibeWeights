"""Private counterfactuals, selective questioning, replay and held-out transfer."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path
from time import perf_counter

from lineage11p import SEEDS, compare, protected
from tasks11p import Law, WORLDS, materials, panel, render, witnesses
from vibeweights.journal11p import Journal
from vibeweights.school10 import digest, encode, require
from vibeweights.worlds11p import Worlds, parse

MODES = ('invent', 'offered', 'random', 'repeat', 'selective', 'small', 'skip')


def rounds(book, seed, mode, offers, teacher, indices):
    for j in indices:
        before = book.scores[:]
        q = book.ask(seed, j, mode, offers[j] if mode in ('offered', 'random') else None)
        require(book.scores == before, 'simulation changed evidence')
        reply = teacher(q['ep']) if q['request'] else None
        book.commit(reply, digest([q, reply]))
        if reply is None:
            require(before == book.scores, 'unpaid feedback')


def run_arm(worlds, identity, lessons, seed, mode, offers, law):
    def new():
        return Journal(worlds, identity, lessons)
    def restore(saved):
        return Journal.restore(worlds, identity, lessons, *saved)
    def teach(book, indices):
        rounds(book, seed, mode, offers, law, indices)
    live = new()
    if mode != 'skip':
        teach(live, range(1))
        first = live.save()
        teach(live, range(1, 3))
        middle = live.save()
        live = restore(middle)
        teach(live, range(3, 6))
    final = live.save()
    live = restore(final)
    if mode == 'invent':
        uninterrupted = new()
        teach(uninterrupted, range(6))
        require(uninterrupted.save() == final, 'restart drift')
        # Withdraw the second proposal, its reply, and all later events derived from it.
        revised = restore(first)
        teach(revised, range(2, 6))
        fresh = new()
        teach(fresh, [0, 2, 3, 4, 5])
        require(fresh.save() == revised.save() != final and
                len(revised.events) == 5, 'withdrawal failed')
        require(not {e['approval'] for e in live.events[1:]} &
                {e['approval'] for e in revised.events[1:]}, 'stale reply reused')
    events = live.events
    stats = [e['proposal']['stats'] for e in events]
    tallies = {k: sum(s[k] for s in stats) for k in ('predictions', 'inspected', 'generated',
                                                    'novel', 'unused')}
    paid = sum(e['reply'] is not None for e in events)
    if mode not in ('selective', 'skip'):
        require(paid == 6, 'extra teacher help')
    require(tallies['predictions'] == 12*tallies['inspected'] and
            tallies['inspected'] == {'small': 24, 'skip': 0}.get(mode, 96), 'unmatched search')
    pick = worlds.best(live.scores)
    result = dict(receipt=final[1], paid=paid, **tallies, tie=live.scores.count(max(live.scores)),
                  choice=worlds.keys[pick], bytes=len(final[0]), disagreements=[s['disagreement'] for s in stats])
    if mode == 'invent':
        result.update(revision=revised.save()[1], approvals=[e['approval'] for e in events],
                      before_revision=first[1])
    return result, live, pick


def assess(worlds, pick, data):
    def correct(x):
        return worlds.simulate(pick, x)
    result = {}
    for kind in ('single', 'novel'):
        guesses = [(correct(x), y) for x, y in data[kind]]
        result[kind] = [sum(a[i] == b[i] for a, b in guesses) for i in (0, 1)]
        result[kind].append(sum(a == b for a, b in guesses))
    for kind in ('flip', 'stable'):
        pairs = [[(correct(ep)[0], y[0]) for ep, y in pair] for pair in data[kind]]
        result[kind] = [sum(pair[0][0] != pair[1][0] for pair in pairs),
                        sum(all(a == b for a, b in pair) for pair in pairs)]
    return result


def surface(data, meanings):
    for ep, _ in data['single']+data['novel']:
        for style in (False, True):
            text = render(ep, meanings, style)
            require(parse(text, meanings) == ep, 'changed episode in text')
    require(parse(text, {}) is None and parse('Nicht belegt.', meanings) is None,
            'malformed text accepted')
    first = ep[1][0][3]
    word = sorted(w for w, sign in meanings.items() if sign == first)[0]
    require(parse(text.replace(word, 'unbelegt'), meanings) is None, 'unknown verb accepted')


def experiment(seed, tag, parent, live, archive):
    law = Law(tag)
    raw, offers = materials(seed)
    lessons = [(ep, law(ep)) for ep in raw]
    start = perf_counter()
    worlds = Worlds(live.open.model, lessons)
    costs = {'formation': perf_counter()-start}
    ids = {mode: digest(['pt11p', parent, seed, mode, lessons, offers]) for mode in MODES}
    outcomes, books, picks = {}, {}, {}
    for mode in MODES:
        t = perf_counter()
        record, book, pick = run_arm(worlds, ids[mode], lessons, seed, mode, offers, law)
        costs[mode] = perf_counter()-t
        if archive:
            (archive/f'{seed}-{tag}-{mode}.json').write_text(book.save()[0], encoding='utf-8')
        outcomes[mode], books[mode], picks[mode] = record, book, pick
    confirmed = books['invent'].scores
    picks['old_access'] = worlds.best(confirmed, old_access=True)
    picks['old_effect'] = worlds.best(confirmed, old_effect=True)
    picks['original'] = live.open.leaders[0]
    data = panel(seed, tag)
    surface(data, live.pupil.meanings)
    errors = witnesses(data, tag)
    cached = {}
    for mode, pick in picks.items():
        if pick not in cached:
            cached[pick] = assess(worlds, pick, data)
        outcomes.setdefault(mode, dict(choice=worlds.keys[pick]))['test'] = cached[pick]
    require(all(b.save()[1] == outcomes[m]['receipt'] for m, b in books.items()), 'test mutation')
    return dict(train=digest(lessons), exam=digest(data), reopened=worlds.errors,
                trials=worlds.trials, specs=worlds.specs, old_errors=errors,
                hypotheses=len(worlds.keys), paths=worlds.paths[len(errors):], arms=outcomes), costs


def run(seed, folder, parents=None, records=None, archive=None):
    results, times = {}, {}
    with protected(seed, folder, parents, records) as (live, active, previous, proof):
        for tag in WORLDS:
            results[tag], times[tag] = experiment(seed, tag, proof['parent'], live, archive)
    return dict(seed=seed, proof=proof, worlds=results), dict(seed=seed, times=times)


def report(rows):
    require([r['seed'] for r in rows] == SEEDS, 'missing course')
    def score(row, mode):
        return sum(row['worlds'][w]['arms'][mode]['test'][k][1]
                   for w in ('plus', 'scale') for k in ('flip', 'stable'))
    comparisons = {m: compare(rows, lambda r: score(r, 'invent')-score(r, m))
                   for m in MODES[1:]}
    return dict(protocol='pt11p-inquiry-v1', comparisons=comparisons, rows=rows,
                grade_one=False, autonomous_release=False)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('folder', type=Path)
    parser.add_argument('--parents', type=Path)
    parser.add_argument('--records', type=Path)
    parser.add_argument('--archive', type=Path)
    parser.add_argument('--timing', type=Path)
    parser.add_argument('--workers', type=int, default=2)
    args = parser.parse_args()
    if args.archive:
        args.archive.mkdir(parents=True, exist_ok=False)
    job = partial(run, folder=args.folder, parents=args.parents, records=args.records, archive=args.archive)
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        results = list(pool.map(job, SEEDS))
    if args.timing:
        args.timing.write_text(encode([t for _, t in results])+'\n', encoding='utf-8')
    print(encode(report([r for r, _ in results])))
