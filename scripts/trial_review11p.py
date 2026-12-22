"""Fresh starts for late contradictions and confirmation of context changes."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path
from random import Random

from lineage11p import SEEDS, compare, protected
from trial_inquiry11p import assess, Journal
from trial_return11p import streams, measure, process, outputs
from tasks11p import Law, example, panel
from vibeweights.routes11o import execute
from vibeweights.school10 import digest, require, encode
from vibeweights.worlds11p import Worlds


def ambiguous(seed, model, teacher):
    rng = Random(f'late/{seed}')
    lessons = []
    while len(lessons) < 40:
        chain = len(lessons) >= 32
        ep = example(rng, 2 if chain else 1, chain=chain)
        labels = teacher(ep)
        if execute(model, ep, 3) == labels and (ep, labels) not in lessons:
            lessons.append((ep, labels))
    return lessons


def run_questions(seed, parent, model, teacher, lessons, flexible, stop=6):
    initial = Worlds(model, lessons)
    require(initial.errors == 0 and not initial.specs, 'premature change')
    identity = digest([seed, parent, lessons, flexible])
    history = Journal(initial, identity, lessons)
    worlds = initial
    trigger = None
    prior = None
    basis = lessons
    for j in range(stop):
        checkpoint = history.save()
        question = history.ask(seed, j, 'invent', None)
        reply = teacher(question['ep'])
        rejected = all(worlds.simulate(i, question['ep']) != reply for i in range(len(worlds.keys)))
        history.commit(reply, digest([question, reply]))
        if flexible == 'sequence':
            # Different candidates can explain each isolated answer even though
            # no single candidate explains all confirmed evidence.
            rejected = max(history.scores) < len(lessons) + j + 1
        if trigger is None and rejected:
            trigger = j
            if flexible:
                prior = checkpoint
                # Recover the archive independently from the confirmed prefix.
                basis = lessons + [(e['proposal']['ep'], tuple(e['reply'])) for e in history.events]
                worlds = Worlds(model, basis, beam=32, force=True)
                origin = digest([identity, history.save()[1], worlds.specs])
                history = Journal(worlds, origin, basis)
    if prior:
        baseline = Journal.restore(initial, identity, lessons, *prior)
        _, _, replay = run_questions(seed, parent, model, teacher, lessons, flexible, stop=trigger)
        require(baseline.save()[1] == replay['receipt'], 'trigger withdrawal failed')
    history = Journal.restore(worlds, history.identity, basis, *history.save())
    chosen = worlds.best(history.scores)
    return worlds, chosen, dict(receipt=history.save()[1], trigger=trigger, paid=stop,
                                withdrawn=prior[1] if prior else None, trials=worlds.trials,
                                choice=worlds.keys[chosen], candidates=len(worlds.keys))


def late(live, seed, parent, tag):
    teacher = Law(tag)
    model = live.open.model
    lessons = ambiguous(seed, model, teacher)
    runs = {k: run_questions(seed, parent, model, teacher, lessons, k == 'open')
            for k in ('fixed', 'open')}
    cases = panel(seed, tag)
    result = {}
    for key, (worlds, pick, record) in runs.items():
        result[key] = dict(record, test=assess(worlds, pick, cases))
    require(result['open']['trigger'] == result['fixed']['trigger'], 'different prefix')
    return dict(train=digest(lessons), exam=digest(cases), **result)


def context(seed, live, active, groups, parent):
    pupil = live.pupil
    current = [m.selected for m in pupil.methods]
    entry = [m.selected for m in active.methods]
    sequence = [(outputs(pupil, text), (a, b)) for group in groups for text, a, b in group]
    period = len(sequence[0][0][0])
    result = {}
    for mode in ('context', 'patient'):
        key = digest([seed, mode, parent, groups])
        trace, checkpoints = process(sequence, current, entry, mode, period, key, True)
        require((trace, checkpoints) == process(sequence, current, entry, mode, period, key, False),
                'confirmation drift')
        metrics = measure(trace, sequence, list(map(len, groups)))
        require(metrics['evaluations'] == len(sequence)*12, 'different budget')
        result[mode] = metrics
    return dict(stream=digest(groups), **result)


def run(seed, folder, parents=None, records=None):
    fresh = seed+40
    with protected(seed, folder, parents, records) as (live, active, previous, proof):
        worlds = {w: late(live, fresh, proof['parent'], w) for w in ('plus', 'scale')}
        mixed, same, _ = streams(fresh, previous, len(live.pupil.methods[0].rules)+1)
        rotating = context(fresh, live, active, mixed, proof['parent'])
        stable = context(fresh, live, active, same, proof['parent'])
    return dict(seed=seed, fresh=fresh, proof=proof, worlds=worlds, rotating=rotating, stable=stable)


def report(rows):
    require([r['seed'] for r in rows] == SEEDS, 'incomplete trial')
    def score(row, mode):
        return sum(w[mode]['test'][k][1] for w in row['worlds'].values() for k in ('flip', 'stable'))
    comparisons = dict(reopen=compare(rows, lambda r: score(r, 'open')-score(r, 'fixed')),
                       patient=compare(rows, lambda r: r['rotating']['patient']['joint']-
                                       r['rotating']['context']['joint']))
    return dict(protocol='pt11p-review-v1', comparisons=comparisons, rows=rows)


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
