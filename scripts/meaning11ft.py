"""Paired, synthetic FT experiment. Replay consumes only the head, host and paid tickets."""
from collections import Counter
from dataclasses import replace
import json
from pathlib import Path
from random import Random
import subprocess
import sys
from tempfile import TemporaryDirectory

REPLAY = __name__ == '__main__' and sys.argv[1:] == ['--replay']
if REPLAY:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))

from vibeweights import meaning11ft as ft, context11fh as context
from vibeweights.assess11fa import encode, pin
from vibeweights.contrast11ew2 import Review

if not REPLAY:
    if __package__:
        from . import context11fh as fh
    else:
        import context11fh as fh

STARTS = range(11001, 11017)
TRAIN = 'ventil deckel stecker kabel leitung filter feder griff pumpe schalter platte regler kurbel lager kette hebel'.split()
EXAM = 'schlauch motor sicherung schraube sensor taste bolzen halter'.split()
HINTS = [(word, time) for word in ('wartung', 'betrieb', 'diagnose', 'einsatz')
         for time in ('heute', 'morgen')]
ARMS = ('check', 'release', 'direct', 'table', 'learned', 'swapped', 'literal', 'withdrawn', 'both_wrong')
ANCHORS = ('ofen', 'ton')
ACT = ft.ACTIONS


def require(ok, msg):
    if not ok:
        raise ArithmeticError(msg)


def snapshot(reverse):
    (parent, _, eq, ew), _ = fh.ew.teach(fh.TOPICS[0], reverse)
    reviews = tuple(Review(w+' probe verlegt', w == 'ton', t)
                    for w in ANCHORS for t in ('beta', 'delta'))
    raw = context.encode(pin(ew), reviews)
    return [raw.decode(), pin(raw), fh.ROOTS['independent'], ew.decode(), pin(ew),
            eq.decode(), pin(eq), parent, fh.SCOPE, fh.CUE]


def restore(data):
    raw, rev, roots, ew, ew_pin, eq, eq_pin, parent, scope, cue = data
    origins = tuple(map(tuple, roots))
    model = context.restore(raw.encode(), rev, origins, ew.encode(), ew_pin,
                            eq.encode(), eq_pin, parent)[0]
    return ft.Host(model, rev, scope, cue, origins)


def scenarios(seed, exam):
    # Independent random streams. Objects identify disjoint reports within a host.
    rng = Random(f'ft-{seed}-{exam}')
    for anchor in ANCHORS:
        items = (EXAM if exam else TRAIN).copy()
        rng.shuffle(items)
        for i, item in enumerate(items):
            h = i % len(HINTS)
            hint = HINTS[h]
            if exam:
                hint = hint[::-1]
            # In half the workshops preparation predicts the complementary need.
            hot = ((h // 2) % 2) ^ ((seed // 2) % 2) ^ int(rng.randrange(8) == 0)
            truth = tuple(rng.randrange(4) != 0 for _ in ACT)
            yield anchor, item, ' '.join(hint), hot, truth


def uses(anchor, item, hot, truth, role, exam):
    # Simulator's authored strings and labels, independent of the FT parser.
    words = (('geprueft', 'begutachtet', 'untersucht'),
             ('freigegeben', 'zugelassen', 'genehmigt'))
    for i, (literal, first, second) in enumerate(words):
        target = role if truth[i] else None
        if i == hot:
            yield f'{item} {literal} {anchor}', target
            yield f'{second} {item} {anchor}' if exam else f'{anchor} {item} {first}', target
        yield f'{item} {first} {anchor}' if exam else f'{anchor} {item} {literal}', target
    yield f'{anchor} {item} erledigt', None


def purchase(host, anchor, item, action, truth, wrong=False):
    focus = host.question(anchor, item, action)
    votes = tuple(truth[ACT.index(action)] != wrong for _ in ('beta', 'delta'))
    raw = ft.fm.record(focus, 'relation', votes, host.origins)
    return (focus, (raw, pin(raw))), len(votes)


def score(outputs, targets):
    counts = Counter()
    for (answer, path), goal in zip(outputs, targets, strict=True):
        if answer is None:
            counts['silent' if goal is None else 'lost'] += 1
        else:
            require(path == 'clarified', 'unpaid answer')
            counts['right' if goal == answer else 'wrong'] += 1
    require(outputs[-1] == (None, 'unresolved'), 'ambiguous grant')
    counts['ambiguous'] = 1
    counts['points'] = counts['right'] - 4*counts['wrong']
    return counts


def observe(host, hint, anchor, item):
    result, path = host.reader.decide(host.scope, f'{anchor} {item} {hint}', host.cue)
    require(path == 'outside' and result.answer is not None, 'wrong route')


def teach(host, seed, roles):
    rng = Random(f'explore-{seed}')
    lessons, contacts = [], 0
    for anchor, item, hint, hot, truth in scenarios(seed, False):
        observe(host, hint, anchor, item)
        action = rng.choice(ACT)
        ticket, paid = purchase(host, anchor, item, action, truth)
        contacts += paid
        texts, targets = zip(*uses(anchor, item, hot, truth, roles[anchor], False))
        stats = score([host.apply(t, ticket) for t in texts], targets)
        require(not stats['wrong'], 'false lesson grant')
        lessons.append((hint, action, stats['points']))
    require(contacts == 64, 'lesson costs')
    return lessons, contacts


def bind(host, seed):
    # Repeated objects in two workshops are different facts, even if FH
    # itself is identical. The scope stamp never enters the policy.
    return replace(host, revision=pin(encode(['ft', host.revision, seed])))


def replay(hosts, jobs):
    loaded = [restore(d) for d in hosts]
    answers = []
    for index, serial, weights, rows in jobs:
        host = bind(loaded[index], serial)
        for hint, anchor, item, raw, digest, texts in rows:
            action = ft.choose(weights, hint)
            focus = host.question(anchor, item, action)
            ticket = focus, (raw.encode(), digest)
            answers.append([action, [host.apply(t, ticket) for t in texts]])
    return answers


def restart(hosts, jobs, expected):
    cmd = [sys.executable, '-I', '-B', '-W', 'error', str(Path(__file__).resolve()), '--replay']
    with TemporaryDirectory() as root:
        raw = subprocess.check_output(cmd, cwd=root, input=encode([hosts, jobs]), timeout=60)
    require(raw == encode(expected), 'changed replay')
    return pin(raw)


def trial(host, seed, index):
    host = bind(host, seed)
    roles = dict(zip(ANCHORS, fh.TERMS[::-1] if index else fh.TERMS, strict=True))
    lessons, contacts = teach(host, seed, roles)
    weights, table = ft.fit(lessons)
    swapped, _ = ft.fit((h, ACT[1-ACT.index(a)], r) for h, a, r in lessons)
    totals = {arm: Counter(right=0, wrong=0, lost=0, silent=0) for arm in ARMS}
    jobs, expected, cases = [], [], []
    for anchor, item, hint, hot, truth in scenarios(seed, True):
        observe(host, hint, anchor, item)
        learned = ft.choose(weights, hint)
        direct = ACT[int(bool(set(hint.split()) & {'betrieb', 'einsatz'}))]
        picks = (*ACT, direct, table[ft.features(hint)], learned, ft.choose(swapped, hint),
                 learned, learned, learned)
        texts, targets = zip(*uses(anchor, item, hot, truth, roles[anchor], True))
        cases.append([anchor, item, hint, hot, truth, ''.join(str(ACT.index(a)) for a in picks)])
        for arm, action in zip(ARMS, picks, strict=True):
            ticket, paid = purchase(host, anchor, item, action, truth, arm == 'both_wrong')
            if arm == 'withdrawn':
                ticket = None
            out = [host.apply(t, ticket, transfer=arm != 'literal') for t in texts]
            stats = score(out, targets)
            require(arm == 'both_wrong' or not stats['wrong'], 'foreign grant')
            totals[arm].update(stats)
            totals[arm]['contacts'] += paid
            if arm == 'learned':
                raw, digest = ticket[1]
                jobs.append([hint, anchor, item, raw.decode(), digest, texts])
                expected.append([action, out])
    for arm, total in totals.items():
        total['training'] = contacts if arm not in ARMS[:3] else 0
        require(total['contacts'] == 32, 'exam costs')
    report = dict(seed=seed, reverse=bool(index), weights=weights, cases=cases,
                  lessons=pin(encode(lessons)), totals=totals)
    return report, [index, seed, weights, jobs], expected


def run():
    data = [snapshot(reverse) for reverse in (False, True)]
    hosts = [restore(d) for d in data]
    trials, jobs, expected = [], [], []
    for seed in STARTS:
        index = seed % 2
        report, job, answers = trial(hosts[index], seed, index)
        trials.append(report)
        jobs.append(job)
        expected.extend(answers)
    digest = restart(data, jobs, expected)
    points = {arm: [t['totals'][arm]['points'] for t in trials] for arm in ARMS}
    best = max(ARMS[:4], key=lambda a: sum(points[a]))
    delta = [x-y for x, y in zip(points['learned'], points[best], strict=True)]
    goal = (sum(points['learned']) > max(sum(points[best]), sum(points['swapped']))
            and sum(d > 0 for d in delta) > sum(d < 0 for d in delta))
    return dict(schema='vw-ft-1', arms=ARMS, trials=trials, best=best, delta=delta,
                replay=digest, goal=goal)


if __name__ == '__main__':
    if REPLAY:
        sys.stdout.buffer.write(encode(replay(*json.load(sys.stdin))))
    elif not sys.argv[1:]:
        print(encode(run()).decode())
    else:
        raise SystemExit('usage: meaning11ft.py')
