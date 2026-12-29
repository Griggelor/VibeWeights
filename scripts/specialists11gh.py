"""Simultaneous use of two separately trained competencies on unseen inputs."""
from itertools import combinations
import json
from pathlib import Path
from random import Random
from secrets import token_urlsafe
import subprocess
import sys
from tempfile import TemporaryDirectory

CHILD = __name__ == '__main__' and sys.argv[1:] == ['--apply']
if CHILD:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'src'))

from vibeweights.specialists11gh import Expert, Team, dot, normalized, pin, wire

STARTS = range(20000, 20128)
WORDS = ('wartung', 'betrieb', 'diagnose', 'einsatz')
MEMBERS = tuple('ABCDEF')
WORLDS = ('separate', 'related')
ARMS = ('local', *MEMBERS, 'overall', 'by_word', 'uniform', 'ungrouped', 'grouped')
WIDTH = 9


def require(ok, message):
    if not ok:
        raise ArithmeticError(message)


def validate(starts, allowed):
    if (type(starts) not in (tuple, list, range) or not starts
            or any(type(s) is not int or s not in allowed for s in starts)
            or len(set(starts)) != len(starts)):
        raise ValueError('invalid starts')


def pattern(i):
    return tuple(1 if i & (1 << k) else -1 for k in range(WIDTH))


def target(seed, word):
    return pattern(Random(f'gh-rule-{seed}-{word}').randrange(512))


def inputs(seed):
    # Per activity disjoint slots for 6 sources, local, later and held-out exam.
    return {w: Random(f'gh-input-{seed}-{w}').sample(range(512), 228) for w in WORDS}


def paid(label, words, rules, values, start, n):
    """First close all uniform choices. Only success of the chosen bit is returned."""
    rng = Random(label)
    choices = [(word, pattern(i), rng.randrange(2)) for word in words
               for i in values[word][start:start+n]]
    require(len(choices) == len(words)*n, 'missing observation')
    lessons = []
    for word, x, action in choices:
        success = (dot(x, rules[word]) < 0) == action
        lessons.append((word, x, (-1)**action * (1 if success else -1)))
    return tuple(lessons)


def donor(seed, world, i, data, truth):
    if world not in WORLDS or i not in range(len(MEMBERS)):
        raise ValueError('invalid donor')
    origin = 0 if world == 'related' and i >= 4 else i
    bad = Random(f'gh-error-{seed}').choice(WORDS)
    order = Random(f'gh-focus-{seed}').sample(WORDS, 4)
    rules = {}
    for word in WORDS:
        if world == 'related' and word == bad:
            rules[word] = tuple(-x for x in truth[word])
        elif (order.index(word)-origin) % 4 < 2:
            rules[word] = truth[word]
        else:
            rules[word] = pattern(Random(f'gh-skill-{seed}-{origin}-{word}').randrange(512))
    lessons = paid(f'gh-source-{seed}-{origin}', WORDS, rules, data, origin*32, 32)
    return Expert.train(MEMBERS[i], f'origin-{origin}', lessons)


def exam(data):
    used = {w: iter(data[w][204:]) for w in WORDS}
    return tuple((w, pattern(next(used[w]))) for _ in range(8)
                 for pair in combinations(WORDS, 2) for w in pair)


def prepare(seed, world):
    data = inputs(seed)
    truth = {w: target(seed, w) for w in WORDS}
    require(all(len(set(row)) == 228 for row in data.values()), 'shared exam inputs')
    experts = tuple(donor(seed, world, i, data, truth) for i in range(len(MEMBERS)))
    local = Expert.build('local', 'own', dict.fromkeys(WORDS, (0,)*WIDTH))
    base = Team.build(token_urlsafe(24), experts, local)
    first = paid(f'gh-own-{seed}', WORDS, truth, data, 192, 6)
    later = paid(f'gh-later-{seed}', WORDS, truth, data, 198, 6)
    return base, first, later, exam(data)


def winner(team, words):
    # Alignment with aggregate signed evidence, without seeing hidden labels.
    return max(team.experts, key=lambda e: sum(
        next(r for source, _, r in team.routes(w) if source == e) for w in words))


def decisions(team, tasks):
    top = winner(team, WORDS)
    by_word = {w: winner(team, (w,)) for w in WORDS}
    uniform = {w: tuple(map(sum, zip(*(normalized(dict(e.weights)[w])
                                     for e in team.experts), strict=True))) for w in WORDS}
    panels = [e.solve(tasks) for e in (team.local, *team.experts, top)]
    panels.extend([tuple(int(by_word[w].score(w, x) < 0) for w, x in tasks),
                   tuple(int(dot(uniform[w], x) < 0) for w, x in tasks),
                   tuple(int(dot(team.coefficients(w, group=False), x) < 0) for w, x in tasks),
                   team.solve(tasks)])
    return panels


def removal(base, first, later):
    """Only training information selects the strongest role and its largest weight."""
    original = base.learn(first).learn(later)
    raw = original.pack()
    state = Team.restore(raw, pin(raw))
    _, source, word = max((trust, e.source, w) for w in WORDS for e, _, trust in state.routes(w))
    e = next(e for e in state.experts if e.source == source)
    values = dict(e.weights)[word]
    index = max(range(len(values)), key=lambda j: abs(values[j]))
    require(bool(values[index]), 'attempt to revoke a zero coefficient')
    changed = (state.remove_weight(source, word, index), state.remove_source(source),
               state.remove_role(source, word))
    for mode, edited in enumerate(changed):
        # Build a separate trajectory, never invoking the revocation method.
        available = []
        for expert in base.experts:
            weights = dict(expert.weights)
            if expert.source == source:
                if mode == 1:
                    continue
                if mode == 0:
                    weights[word] = tuple(0 if i == index else v for i, v in enumerate(values))
                else:
                    del weights[word]
            available.append(Expert.build(expert.source, expert.origin, weights))
        replay = Team.build(base.owner, available, base.local).learn(first).learn(later)
        require(replay.local == edited.local, 'lost own update')
        for w in WORDS:
            def active(snapshot):
                return [(e.source, e.origin, x, t) for e, x, t in snapshot.routes(w)]
            require(active(replay) == active(edited) and replay.coefficients(w) == edited.coefficients(w),
                    'damaged surviving competency')
        if mode == 2:
            require(edited.experts == state.experts, 'muted role modified weights')
    return [source, word, index], (state, *changed)


def restart(jobs, script):
    cmd = [sys.executable, '-I', '-B', '-W', 'error', str(Path(script).resolve()), '--apply']
    with TemporaryDirectory() as cwd:
        raw = subprocess.check_output(cmd, cwd=cwd, input=wire(jobs), timeout=80)
    decoded = json.loads(raw)
    require(raw == wire(decoded), 'noncanonical worker output')
    return decoded, pin(raw)


def apply(jobs):
    answers = []
    for heads, task_rows in jobs:
        tasks = tuple((w, tuple(x)) for w, x in task_rows)
        group = [Team.restore(s.encode(), p).solve(tasks) for s, p in heads]
        answers.append(group)
    return answers


def mask(bits):
    return sum(int(bit) << i for i, bit in enumerate(bits))


def pairs(correct):
    return mask(correct[2*j] and correct[2*j+1] for j in range(len(correct)//2))


def diff(d):
    return [sum(d), sum(v > 0 for v in d), sum(v < 0 for v in d), min(d), max(d), sum(v*v for v in d)]


def summarize(rows):
    results = {}
    for world in WORLDS:
        group = [r for r in rows if r[1] == world]
        scores = [[int(h, 16).bit_count() for h in r[3]] for r in group]
        deltas = {arm: diff([v[-1]-v[j] for v in scores]) for j, arm in enumerate(ARMS[:-1])}
        if world == 'separate':
            require(all(r[3][-1] == r[3][-2] for r in group), 'wrong grouping')
        passed = all(d > 0 and w > l for a, (d, w, l, *_) in deltas.items()
                     if a != 'ungrouped' or world != 'separate')
        results[world] = dict(pairs=list(map(sum, zip(*scores, strict=True))),
                              singles=list(map(sum, zip(*(r[2] for r in group), strict=True))),
                              diffs=deltas, gained=sum(r[4] for r in group), dropped=sum(r[5] for r in group),
                              joint_only=sum(r[6] for r in group), shared_error=sum(r[7] for r in group),
                              changed=list(map(sum, zip(*(r[9] for r in group), strict=True))),
                              passed=passed)
    return results


def job(heads, tasks):
    raw = [t.pack() for t in heads]
    return ([(s.decode(), pin(s)) for s in raw], tasks)


def run(starts=STARTS):
    validate(starts, STARTS)
    jobs, records, solo = [], [], []
    for seed in starts:
        for world in WORLDS:
            base, first, later, tasks = prepare(seed, world)
            team = base.learn(first)
            panels = decisions(team, tasks)
            key, checks = removal(base, first, later)
            before = [t.solve(tasks) for t in (team, *checks)]
            require(world != 'separate' or panels[-1] == panels[-2], 'different group decisions')
            jobs.append(job((team, *checks), tasks))
            solo.append(job((team,), tasks))
            records.append((seed, world, tasks, panels, key, before))
    outputs, digest = restart(jobs, __file__)
    alone, separate = restart(solo, __file__)
    rows = []
    for record, checked, only in zip(records, outputs, alone, strict=True):
        seed, world, tasks, panels, key, before = record
        require(wire(only) == wire([before[0]]) and wire(checked) == wire(before), 'restart mismatch')
        panels[-1] = tuple(only[0])
        rules = {w: target(seed, w) for w in WORDS}
        goals = [int(dot(x, rules[w]) < 0) for w, x in tasks]
        right = [[x == y for x, y in zip(plan, goals, strict=True)] for plan in panels]
        hits = list(map(pairs, right))
        all_single = 0
        for solved in hits[:1+len(MEMBERS)]:
            all_single |= solved
        unanimous = sum(not any(g) for g in zip(*right[1:7], strict=True))
        moved = [sum(a != b for a, b in zip(checked[1], v, strict=True)) for v in checked[2:]]
        rows.append([seed, world, list(map(sum, right)), [format(m, '012x') for m in hits],
                     (hits[-1] & ~hits[0]).bit_count(), (hits[0] & ~hits[-1]).bit_count(),
                     (hits[-1] & ~all_single).bit_count(), unanimous, key, moved])
    results = summarize(rows)
    return dict(schema='vw-gh-1', arms=ARMS, fields=['seed', 'world', 'singles', 'pairs', 'gained',
                'dropped', 'joint_only', 'shared_error', 'revoked', 'changed'],
                cost=dict(each_source=128, local=24, later=24), rows=rows,
                replay=digest, isolated=separate, summary=results, passed=all(v['passed'] for v in results.values()))


if __name__ == '__main__':
    if CHILD:
        sys.stdout.buffer.write(wire(apply(json.load(sys.stdin))))
    elif not sys.argv[1:]:
        print(wire(run()).decode())
    else:
        raise SystemExit('usage: specialists11gh.py')
