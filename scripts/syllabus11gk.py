"""When and where to learn. Keep the receiver's underlying GG2 head fixed."""
from collections import Counter
import json
from pathlib import Path
from random import Random
import sys

from vibeweights import syllabus11gk as gk
from vibeweights.assess11fa import encode, pin

if __package__:
    from . import partial11gg2 as gg
else:
    import partial11gg2 as gg

ft = gg.ft
WORDS = gg.WORDS
ARMS = gk.ARMS
WORLDS = ('masked', 'both')
CELLS = tuple(w+'-'+d for w in WORLDS for d in ('flat', 'skew'))
CALIBRATION = range(14865, 15057)
EXAM = range(15057, 15249)
HEAD_ID = 'a89b5a45d810cd6e535cd69bd43512b56d597ad1357df95f437f870b8874b4be'


def reference():
    file = Path(__file__).resolve().parents[1]/'docs/evidence/pt11/social11gf/partial11gg2.json'
    data = file.read_bytes()
    ft.require(pin(data) == HEAD_ID, 'unconfirmed GG2 model')
    return json.loads(data)['model']


def samples(copies, starts):
    for seed in starts:
        for world in WORLDS:
            host = ft.bind(copies[seed % 2], ['gk', seed, world])
            data = [gg.paid(host, seed, world, w, i//4, i) for i, w in enumerate(WORDS*8)]
            ask = Random(f'gk-target-{seed}')
            for word, c in zip(WORDS*2, gg.probes(seed, world), strict=True):
                action = ask.choice(gg.ACTIONS)
                _, r = gg.apply(host, gg.roles(seed)[c.anchor], c, action, True)
                yield tuple(row for row in data if row[0] == word), (word, action, r)


def schedule(seed, skew):
    gap, *known = Random(f'gk-gap-{seed}').sample(WORDS, 4)
    demand = tuple(Random(f'gk-need-{seed}').sample((1, 1, 2, 4), 4)) if skew else (2,)*4
    return gap, known*2, demand


def order(demand):
    return [w for w, n in zip(WORDS, demand, strict=True) for _ in range(n)]


def prepare(host, seed, world, policy, head):
    school = ft.bind(host, ['gk', seed, world])
    gap, initial, _ = schedule(seed, False)
    first = tuple(gg.paid(school, seed, world, w, i//3, i) for i, w in enumerate(initial))
    start = {w: gk.gg.score(head, first, w) for w in WORDS}
    for skew in (False, True):
        _, _, demand = schedule(seed, skew)
        weights, paths = [start], []
        for arm in ARMS:
            branch = ft.bind(school, [skew, arm])
            records = first
            path = []
            for slot in range(6, 14):
                word = gk.choose(policy, head, records, demand, arm)
                visit = sum(w == word for w, _, _ in records)
                records += (gg.paid(branch, seed, world, word, visit, slot),)
                path.append(str(WORDS.index(word)))
            weights.append({w: gk.gg.score(head, records, w) for w in WORDS})
            paths.append(''.join(path))
        hints = [gg.HINTS[WORDS.index(w)] for w in order(demand)]
        yield (gg.job(weights)[0], hints), [seed, world+('-skew' if skew else '-flat'),
                                           WORDS.index(gap), list(demand), paths]


def evaluate(host, seed, label, gap, demand, plans):
    school = ft.bind(host, ['gk', seed, label])
    counts, cases = Counter(), []
    words = order(demand)
    for i, w in enumerate(words):
        cases.append(gg.scene(seed, w, counts[w], i, label.split('-')[0], True))
        counts[w] += 1
    answers = {}
    records = []
    for plan in plans:
        chosen = dict(zip(words, plan, strict=True))
        ft.require(len(plan) == 8 and all(a == chosen[w] for w, a in zip(words, plan)),
                   'changed action within a single activity')
        hits, visible, missing = [], 0, 0
        for w, c, a in zip(words, cases, plan, strict=True):
            if (c, a) not in answers:
                answers[c, a] = gg.apply(school, gg.roles(seed)[c.anchor], c, a, True)
            right, seen = answers[c, a]
            hits.append(right)
            visible += seen
            if w == WORDS[gap]:
                missing += right
        if not records:
            original = hits
        changed = [i for i in range(8) if plan[i] != plans[0][i]]
        gained = sum(hits[i] for i in changed)
        dropped = sum(original[i] for i in changed)
        ft.require(sum(hits)-gained+dropped == sum(original), 'lost old uses')
        code = sum((chosen[w] == gg.ACTIONS[1]) << i for i, w in enumerate(WORDS))
        records.append([code, sum(hits), visible, missing, gained, dropped])
    return records


def run(starts=EXAM, calibration=CALIBRATION):
    starts = gg.validate(starts, EXAM)
    calibration = gg.validate(calibration, CALIBRATION)
    head = reference()
    copies = gg.hosts()
    before = [gg.fz.protected(h) for h in copies]
    policy = gk.fit(head, samples(copies, calibration))
    ft.require(before == [gg.fz.protected(h) for h in copies], 'changed calibration host')
    copies = gg.hosts()
    jobs, rows = [], []
    for seed in starts:
        for world in WORLDS:
            for job, row in prepare(copies[seed % 2], seed, world, policy, head):
                jobs.append(job)
                rows.append(row)
    plans, replay, separate = gg.restart(jobs)
    for row, choices in zip(rows, plans, strict=True):
        records = evaluate(copies[row[0] % 2], *row[:4], choices)
        row.extend([records[0], records[1:]])
    ft.require(before == [gg.fz.protected(h) for h in copies], 'changed host')
    result = gg.summary(rows, ARMS, CELLS)
    return dict(schema='vw-gk-1', gg2=HEAD_ID, model=policy, replay=replay, isolated=separate,
                calibration_contacts=160*len(calibration), exam_contacts=16, teaching_contacts=28,
                arms=ARMS, fields=['choices', 'right', 'visible', 'gap', 'gained', 'dropped'],
                rows=rows, summary=result, passed=all(result[w+'-skew']['passed'] for w in WORLDS))


if __name__ == '__main__':
    if sys.argv[1:]:
        raise SystemExit('usage: syllabus11gk.py')
    print(encode(run()).decode())
