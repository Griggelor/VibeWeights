"""Two matched cohorts with new feedback and interacting changes, PT11O."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
from functools import partial
from pathlib import Path
import re
from time import perf_counter

from lineage11o import lineage, preserve, verify_old
from tasks11o import training, panels
from trial_curriculum11n import items, memory_kib, vocabulary
from vibeweights.continuation11o import Course, MODES
from vibeweights.meaning11m import evidence
from vibeweights.routes11o import POLICIES, execute, read
from vibeweights.school10 import digest, encode, require

COHORTS = [range(1801, 1817), range(1821, 1837)]
TESTS = ('single', 'chain', 'cycle', 'merge', 'alternate')


def retention(pupil, data):
    outputs = {'combined': [], 'neural': []}
    for text, a, b in data:
        for key, values in zip(outputs, pupil.forecast(text), strict=True):
            outputs[key].append(int(tuple(int(p >= .5) for p in values) == (a, b)))
    return outputs


def changes(initial, later):
    return {key: dict(joint=sum(now), lost=sum(a > b for a, b in zip(initial[key], now)),
                      gained=sum(a < b for a, b in zip(initial[key], now)))
            for key, now in later.items()}


def abstention(course, text):
    word = re.search(r', (\w+) ', text)[1]
    unknown = course.answers(text.replace(word, 'unbelegt')) is None
    clone = deepcopy(course.pupil)
    clone.facts['counter'] = evidence('Depot', word, 10, 4, 2, -clone.meanings[word], 0)
    clone.refresh()
    blocked = read(text, clone.meanings) is None
    clone.resolve('counter')
    require(unknown and blocked and clone.save() == course.pupil.save(), 'unsafe word handling')
    return [unknown, blocked]


def evaluate(course, data):
    result = {k: {} for k in MODES}
    delegated = 0
    for name in TESTS:
        guesses = []
        for text, a, b in data[name]:
            predictions, used = course.answers(text)
            guesses.append((predictions, (a, b)))
            delegated += int(used)
        for k in MODES:
            result[k][name] = [sum(p[k][j] == truth[j] for p, truth in guesses) for j in (0, 1)]
            result[k][name].append(sum(p[k] == truth for p, truth in guesses))
    for name in ('flip', 'stable'):
        pairs = [[(course.answers(text)[0], a) for text, a, b in pair] for pair in data[name]]
        for k in MODES:
            result[k][name] = sum(all(p[k][0] == y for p, y in pair) for pair in pairs)
    return result, delegated


def trace(route, data):
    cases = [(read(text, route.pupil.meanings), (a, b))
             for name in ('cycle', 'merge') for text, a, b in data[name]]
    method = route.open
    decisions = [method.predict(x) for x, _ in cases]
    tied = {str(i): sum(execute(method.model, x, i) == y for x, y in cases)
            for i in method.leaders}
    removals = []
    for node in method.model.parents():
        altered = [method.predict(x, drop=node) for x, _ in cases]
        require([method.predict(x) for x, _ in cases] == decisions, 'parent not restored')
        counts = dict(node=node, changed=sum(a != b for a, b in zip(decisions, altered)),
                      joint=sum(a == y for a, (_, y) in zip(altered, cases)))
        removals.append(counts)
    return dict(tied=tied, removed=removals)


def run(seed, parents=None, records=None, archive=None):
    previous = 1701+(seed-1801) % 20
    base, ancestor, active, end = lineage(previous, parents, records)
    original, source = ancestor.save(), active.save()
    old = preserve(base, previous-60)
    lessons = training(seed, active.meanings)
    identity = digest(['pt11o-v1', seed, source[1], lessons])
    state = Course(active, identity)
    frozen, timings = [], []
    for j, phase in enumerate(lessons):
        prior = state.save()
        cost = state.advance(phase)
        checkpoint = state.save()
        t = perf_counter()
        state = Course.restore(ancestor, active, identity, *checkpoint)
        cost['restart'] = perf_counter()-t
        require(verify_old(ancestor, base, previous-60, old) == 1024, 'old decision drift')
        changed = Course.restore(ancestor, active, identity, *prior)
        changed.advance(phase, omit=1)
        fresh = Course(active, identity)
        for i in range(j+1):
            fresh.advance(lessons[i], omit=1 if i == j else None)
        revision = changed.save()
        require(fresh.save() == revision and revision != checkpoint and
                changed.pupil.used == state.pupil.used-1, 'withdrawal mismatch')
        if archive:
            for tag, record in [('normal', checkpoint), ('revised', revision)]:
                (archive/f'{seed}-{j}-{tag}.json').write_text(record[0], encoding='utf-8')
        cost['peak_kib'] = memory_kib()
        timings.append(cost)
        frozen.append((checkpoint, revision))
    # No panel exists in any learning or withdrawal callback.
    data = panels(seed, active.meanings)
    past = [r for f in range(4) for r in items(previous, f, 'exam', 64)]
    initial = retention(active, past)
    for k, field in [('combined', 'joint'), ('neural', 'neural')]:
        require(sum(initial[k]) == sum(x[field] for x in end['exam'][:4]), 'wrong PT11N scores')
    phases = []
    for j, (checkpoint, revision) in enumerate(frozen):
        live = Course.restore(ancestor, active, identity, *checkpoint)
        revised = Course.restore(ancestor, active, identity, *revision)
        require(live.pupil.meanings == vocabulary(previous), 'word drift')
        scores, used = evaluate(live, data)
        keep = changes(initial, retention(live.pupil, past))
        after = changes(initial, retention(revised.pupil, past))
        blind = abstention(live, lessons[j][0][0])
        entry = dict(phase=j+1, receipt=checkpoint[1], revision=revision[1],
                     used=live.pupil.used-active.used, old=1024, facts=len(live.pupil.meanings),
                     abstain=blind, past=keep, withdrawn_past=after, scores=scores,
                     fixed_used=used, checks=live.open.checks, multi=live.open.multi,
                     routes=live.open.scores, flat_routes=live.flat.scores,
                     fixed_trials=live.fixed.trials, fixed_seen=live.fixed.seen,
                     private_search=sum(m.searched for m in live.pupil.methods) -
                                    sum(m.searched for m in active.methods),
                     sizes=dict(total=len(checkpoint[0]), private=len(live.pupil.save()[0]),
                                open=len(encode(live.open.state())), flat=len(encode(live.flat.state())),
                                fixed=len(encode(live.fixed.state()))))
        if j == 3:
            entry['trace'] = trace(live, data)
        require(live.save() == checkpoint and revised.save() == revision, 'evaluation changed weights')
        phases.append(entry)
    require(active.save() == source and ancestor.save() == original and
            preserve(base, previous-60) == old, 'changed lineage')
    return dict(seed=seed, parent=source[1], stream=identity, exam=digest(data),
                initial={k: sum(v) for k, v in initial.items()}, phases=phases,
                open=state.open.model.details(), flat=state.flat.model.details()), timings


def report(rows):
    require([r['seed'] for r in rows] == [s for group in COHORTS for s in group], 'missing courses')
    comparisons = {}
    for arm in MODES[1:]:
        def hits(row, mode):
            names = ('alternate',) if arm == 'position' else ('cycle', 'merge')
            return sum(row['phases'][-1]['scores'][mode][k][2] for k in names)
        scores = []
        for group in COHORTS:
            diffs = [hits(r, 'open')-hits(r, arm) for r in rows if r['seed'] in group]
            wins = sum(d > 0 for d in diffs)
            scores.append(dict(wins=wins, delta=sum(diffs), passed=wins >= 9 and sum(diffs) > 0))
        comparisons[arm] = scores
    return dict(protocol='pt11o-v1', policies=POLICIES, comparisons=comparisons, rows=rows,
                grade_one=False, autonomous_release=False)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--parents', type=Path)
    parser.add_argument('--records', type=Path)
    parser.add_argument('--archive', type=Path)
    parser.add_argument('--timing', type=Path)
    parser.add_argument('--workers', type=int, default=2)
    args = parser.parse_args()
    if args.archive:
        args.archive.mkdir(parents=True, exist_ok=False)
    job = partial(run, parents=args.parents, records=args.records, archive=args.archive)
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        results = list(pool.map(job, [s for group in COHORTS for s in group]))
    if args.timing:
        args.timing.write_text(encode([dict(seed=r['seed'], timing=t) for r, t in results])+'\n',
                               encoding='utf-8')
    print(encode(report([r for r, _ in results])))
