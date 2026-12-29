"""GH independent reproduction, using true binary answers to reconstruct paid feedback."""
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from random import Random

PIN = '6fdd2ce620496b66d8dc07e36ba680b93e1235458529cfeab5729f125483a1bb'
U = 10**6
WORDS = ('wartung', 'betrieb', 'diagnose', 'einsatz')
ARMS = ['local', *'ABCDEF', 'overall', 'by_word', 'uniform', 'ungrouped', 'grouped']


def wire(obj):
    return json.dumps(obj, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def digest(raw):
    return sha256(raw).hexdigest()


def x(i):
    return tuple(int(b)*2-1 for b in format(i, '09b')[::-1])


def target(seed, word):
    return x(Random(f'gh-rule-{seed}-{word}').randrange(512))


def label(a, b):
    return int(sum(i*j for i, j in zip(a, b, strict=True)) < 0)


def learn(samples, truth):
    sums = [0]*9
    for i in samples:
        data = x(i)
        y = (-1)**label(truth, data)
        for k, v in enumerate(data):
            sums[k] += y*v
    return tuple(sums)


def nearest(a, b):
    whole, residual = divmod(abs(a), b)
    return (whole+(2*residual >= b))*(-1 if a < 0 else 1)


def norm(v):
    return [nearest(U*i, sum(map(abs, v)) or 1) for i in v]


def trust(a, b):
    inner = sum(i*j for i, j in zip(a, b, strict=True))
    denom = sum(i*i for i in a)*sum(j*j for j in b)
    return nearest(max(0, inner)**2*U, denom or 1)


def route(local, members, origins):
    weights = [nearest(v, 4) for v in norm(local)]
    for key in sorted(set(origins)):
        active = [v for k, v in zip(origins, members, strict=True) if k == key and v is not None]
        if active:
            terms = [[trust(local, v)*q for q in norm(v)] for v in active]
            for i, values in enumerate(zip(*terms, strict=True)):
                weights[i] += nearest(sum(values), U*len(values))
    return weights


def source_rule(seed, word, origin, related):
    current = target(seed, word)
    if related and word == Random(f'gh-error-{seed}').choice(WORDS):
        return tuple(-v for v in current)
    order = Random(f'gh-focus-{seed}').sample(WORDS, 4)
    if word in (order[origin % 4], order[(origin+1) % 4]):
        return current
    return x(Random(f'gh-skill-{seed}-{origin}-{word}').randrange(512))


def data(seed, related):
    origins = [0, 1, 2, 3, 0, 0] if related else list(range(6))
    rows, held = {}, {}
    for word in WORDS:
        v = Random(f'gh-input-{seed}-{word}').sample(range(512), 228)
        rule = target(seed, word)
        members = [learn(v[32*i:32*(i+1)], source_rule(seed, word, i, related)) for i in origins]
        rows[word] = (members, learn(v[192:198], rule), learn(v[192:204], rule))
        held[word] = iter(v[204:])
    tasks = [(w, x(next(held[w]))) for pair in list(combinations(WORDS, 2))*8 for w in pair]
    return origins, rows, tasks


def removal(origins, rows):
    _, source, word = max((trust(after, v), i, w) for w, (members, _, after) in rows.items()
                          for i, v in enumerate(members))
    raw = rows[word][0][source]
    index = max(range(9), key=lambda k: abs(raw[k]))
    results = []
    for mode in ('before', 'weight', 'source', 'role'):
        cohort = {}
        for w, (members, _, after) in rows.items():
            items = members.copy()
            if mode == 'source' or (mode == 'role' and w == word):
                items[source] = None
            if mode == 'weight' and w == word:
                items[source] = raw[:index]+(0,)+raw[index+1:]
            cohort[w] = route(after, items, origins)
        results.append(cohort)
    return ['ABCDEF'[source], word, index], results


def bits(seq):
    return sum(1 << i for i, flag in enumerate(seq) if flag)


def simulate(seed, world):
    origins, rows, tasks = data(seed, world == 'related')
    strengths = {w: [trust(h, v) for v in group] for w, (group, h, _) in rows.items()}
    global_best = max(range(6), key=lambda i: sum(v[i] for v in strengths.values()))
    models = {}
    for w, (group, h, _) in rows.items():
        best = strengths[w].index(max(strengths[w]))
        avg = list(map(sum, zip(*[norm(v) for v in group])))
        models[w] = [h, *group, group[global_best], group[best], avg,
                     route(h, group, list(range(6))), route(h, group, origins)]
    answers = [[label(models[w][j], xx) for w, xx in tasks] for j in range(len(ARMS))]
    goals = [label(target(seed, w), xx) for w, xx in tasks]
    right = [{i for i in range(len(tasks)) if plan[i] == goals[i]} for plan in answers]
    masks = [bits({2*j, 2*j+1} <= hits for j in range(48)) for hits in right]
    alone = 0
    for m in masks[:7]:
        alone |= m
    wrong = len(tasks) - len(set.union(*right[1:7]))
    key, changes = removal(origins, rows)
    after = [[label(state[w], xx) for w, xx in tasks] for state in changes]
    moved = [sum(a != b for a, b in zip(after[0], row)) for row in after[1:]]
    record = [seed, world, list(map(len, right)), [format(m, '012x') for m in masks],
              (masks[-1] & ~masks[0]).bit_count(), (masks[0] & ~masks[-1]).bit_count(),
              (masks[-1] & ~alone).bit_count(), wrong, key, moved]
    return record, [answers[-1], *after]


def diff(values):
    return [sum(values), sum(v > 0 for v in values), sum(v < 0 for v in values),
            min(values), max(values), sum(n*n for n in values)]


def reconstruct():
    rows, replay, summary = [], [], {}
    for seed in range(20000, 20128):
        for world in ('separate', 'related'):
            row, runs = simulate(seed, world)
            rows.append(row)
            replay.append(runs)
    for world in ('separate', 'related'):
        subset = [r for r in rows if r[1] == world]
        hits = [[int(v, 16).bit_count() for v in item] for item in zip(*(r[3] for r in subset))]
        deltas = {key: diff([a-b for a, b in zip(hits[-1], choices)])
                  for key, choices in zip(ARMS[:-1], hits[:-1])}
        win = all(min(d, w-l) > 0 for name, (d, w, l, *_) in deltas.items()
                  if world == 'related' or name != 'ungrouped')
        summary[world] = dict(pairs=list(map(sum, hits)), singles=list(map(sum, zip(*(r[2] for r in subset)))),
                              diffs=deltas, gained=sum(r[4] for r in subset), dropped=sum(r[5] for r in subset),
                              joint_only=sum(r[6] for r in subset), shared_error=sum(r[7] for r in subset),
                              changed=list(map(sum, zip(*(r[9] for r in subset)))), passed=win)
    return dict(schema='vw-gh-1', arms=ARMS, fields=['seed', 'world', 'singles', 'pairs', 'gained',
                'dropped', 'joint_only', 'shared_error', 'revoked', 'changed'],
                cost=dict(each_source=128, local=24, later=24), rows=rows,
                replay=digest(wire(replay)), isolated=digest(wire([v[:1] for v in replay])),
                summary=summary, passed=all(v['passed'] for v in summary.values()))


def verify():
    raw = Path(__file__).with_name('specialists11gh.json').read_bytes()
    if raw != wire(reconstruct())+b'\n' or digest(raw) != PIN:
        raise ValueError('inconsistent GH evidence')
    print('GH: 256 teams, 147456 joint decisions, 768 removals and digests agree')


if __name__ == '__main__':
    verify()
