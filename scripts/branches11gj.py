"""Lineage-local changes of specialization from paid binary outcomes."""
from dataclasses import replace
from itertools import combinations
import json
from pathlib import Path
from random import Random
from secrets import token_urlsafe
import sys

CHILD = __name__ == '__main__' and sys.argv[1:] == ['--apply']
if CHILD:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'src'))

from vibeweights.branches11gj import Family, Forum
from vibeweights.specialists11gh import dot, pin, wire

if not CHILD:
    if __package__:
        from . import specialists11gh as gh
    else:
        import specialists11gh as gh

STARTS = range(21000, 21096)
WORLDS = ('stable', 'change')
ARMS = ('local', 'local_split', 'merged', 'split', 'shuffle', 'solo', 'joint')
WORDS = ('wartung', 'betrieb', 'diagnose', 'einsatz')


def rule(seed, world, period, w, c, origin=None):
    if world not in WORLDS or period not in (0, 1, 2):
        raise ValueError('unknown period')
    order = Random(f'gj-focus-{seed}').sample(WORDS, 4)
    if origin is not None and (order.index(w)-origin) % 4 >= 2:
        return gh.pattern(Random(f'gj-skill-{seed}-{origin}-{w}').randrange(512))
    changed = Random(f'gj-change-{seed}').sample(WORDS, 2)
    weight = gh.target(seed, w)
    if world == 'change' and period == 1 and c and w in changed:
        return tuple(-v for v in weight)
    return weight


def assignments(seed):
    records = {w: Random(f'gj-order-{seed}-{w}').sample(range(512), 510) for w in WORDS}
    gh.require(all(len(set(x)) == 510 for x in records.values()), 'shared observations')
    return records


def lessons(data, seed, world, period, origin):
    n, offset = (6, 128) if origin is None else (32, origin*32)
    rng = Random(f'gj-ask-{seed}-{period}-{origin}')
    first = period*170 + offset
    records = []
    for w in WORDS:
        rules = [rule(seed, world, period, w, c, origin) for c in (0, 1)]
        for j, index in enumerate(data[w][first:first+n]):
            x, c, action = gh.pattern(index), j % 2, rng.randrange(2)
            success = action == (dot(rules[c], x) < 0)
            records.append((w, c, x, (-1)**(action+int(not success))))
    gh.require(len(records) == n*4, 'unequal teaching')
    return tuple(records)


def tasks(data, period, exam):
    first = period*170 + (146 if exam else 134)
    n = 24 if exam else 12
    columns = {w: iter(data[w][first:first+n]) for w in WORDS}
    return tuple((w, (k+i) % 2, gh.pattern(next(columns[w])))
                 for k in range(n//3) for pair in combinations(WORDS, 2) for i, w in enumerate(pair))


def labels(seed, world, period, assignments):
    rules = {(w, c): rule(seed, world, period, w, c) for w in WORDS for c in (0, 1)}
    return tuple(int(dot(rules[w, c], x) < 0) for w, c, x in assignments)


def build(data, seed, world, period, prior, isolated):
    families = tuple(Family.birth(key, lessons(data, seed, world, period, i))
                     for i, key in enumerate('ABCD'))
    local = Family.birth('own', lessons(data, seed, world, period, None))
    forum = Forum(token_urlsafe(24), families, local, prior, period)
    parent = forum.pack()
    pilot = tasks(data, period, False)
    issued, stamp = forum.propose(pilot)
    goals = labels(seed, world, period, pilot)
    observations = tuple(a == b for a, b in zip(issued, goals, strict=True))
    selected, _, deltas = forum.settle(pilot, issued, observations, stamp)
    # Isolated quality of the two forms uses exactly the same observed
    # binary outcomes. On ties that separate control retains its own history.
    solo = tuple(k for k, (_, s) in zip(forum.keys(), deltas, strict=True)
                 if s > 0 or (s == 0 and k in isolated))
    random = tuple(sorted(Random(f'gj-shuffle-{seed}-{period}').sample(forum.keys(), len(selected.split))))
    gh.require(forum.pack() == parent and len(issued) == 48, 'changed parent or cost')
    exam = tasks(data, period, True)
    united = local.merged()
    heads = [tuple(int(united.score(w, x) < 0) for w, _, x in exam),
             tuple(int((local.left, local.right)[c].score(w, x) < 0) for w, c, x in exam)]
    heads.extend(replace(selected, split=k).solve(exam) for k in ((), forum.keys(), random, solo))
    heads.append(selected.solve(exam))
    keys = forum.keys()
    change = [len(set(selected.split)-set(prior)), len(set(prior)-set(selected.split))]
    designs = [gh.mask(k in sel for k in keys) for sel in (prior, selected.split, solo, random)]
    return selected, solo, heads, exam, [seed, world, period, designs, change, deltas]


def apply(jobs):
    output = []
    for raw, expected, rows in jobs:
        forum = Forum.restore(raw.encode(), expected)
        output.append(forum.solve(tuple((w, c, tuple(x)) for w, c, x in rows)))
    return output


def summary(rows):
    results = {}
    for world in WORLDS:
        group = [r for r in rows if r[1] == world]
        scores = [[int(x, 16).bit_count() for x in row[6]] for row in group]
        by_start = [list(map(sum, zip(*scores[i:i+3], strict=True))) for i in range(0, len(scores), 3)]
        diffs = {a: gh.diff([s[-1]-s[j] for s in by_start]) for j, a in enumerate(ARMS[:-1])}
        periods = [list(map(sum, zip(*scores[k::3], strict=True))) for k in range(3)]
        switches = [list(map(sum, zip(*(r[4] for r in group[k::3]), strict=True))) for k in range(3)]
        results[world] = dict(diffs=diffs, periods=periods, switches=switches,
                              gained=sum(r[7] for r in group), dropped=sum(r[8] for r in group),
                              passed=all(d > 0 and w > l for d, w, l, *_ in diffs.values()))
    return results


def run(starts=STARTS):
    gh.validate(starts, STARTS)
    jobs, records = [], []
    for seed in starts:
        data = assignments(seed)
        for world in WORLDS:
            prior = solo = ()
            for period in range(3):
                selected, solo, heads, exam, record = build(data, seed, world, period, prior, solo)
                prior = selected.split
                raw = selected.pack()
                jobs.append((raw.decode(), pin(raw), exam))
                records.append((record, heads, exam))
    results, digest = gh.restart(jobs, __file__)
    rows = []
    for (record, heads, exam), answer in zip(records, results, strict=True):
        gh.require(wire(answer) == wire(heads[-1]), 'changed application')
        goals = labels(*record[:3], exam)
        hits = [gh.pairs([a == b for a, b in zip(plan, goals, strict=True)]) for plan in heads]
        record.extend([[format(h, '012x') for h in hits], (hits[-1] & ~hits[2]).bit_count(),
                       (hits[2] & ~hits[-1]).bit_count()])
        rows.append(record)
    report = summary(rows)
    return dict(schema='vw-gj-1', arms=ARMS, cost=dict(each_line=128, own=24, trial=48),
                fields=['seed', 'world', 'period', 'splits', 'changes', 'advantages', 'pairs', 'gained', 'dropped'],
                rows=rows, replay=digest, summary=report, passed=all(v['passed'] for v in report.values()))


if __name__ == '__main__':
    if CHILD:
        sys.stdout.buffer.write(wire(apply(json.load(sys.stdin))))
    elif not sys.argv[1:]:
        print(wire(run()).decode())
    else:
        raise SystemExit('usage: branches11gj.py')
