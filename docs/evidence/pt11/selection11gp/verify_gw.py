"""Reproduce the GW observations, decisions and all counterfactual applications."""
from fractions import Fraction
from itertools import permutations
from pathlib import Path
from random import Random
import runpy

gt = runpy.run_path(str(Path(__file__).with_name('verify_gt.py')))
gp, gh, wire, digest, WORDS = (gt[k] for k in ('gp', 'gh', 'wire', 'digest', 'WORDS'))
WORLDS = ('stable', 'turn', 'double')
ARMS = ('local', 'all_gt', 'all_gh', 'free', 'current', 'sum', 'concentrated', 'selected')
PIN = '075fbe7d040bbb38bc633571ebf21995db55a455c1d5fdfbb5aa8e925afa8c57'


def choice(scores, unrestricted=False):
    if unrestricted:
        return [r.index(max(r)) for r in scores]
    values = {a: sum(row[i] for row, i in zip(scores, a)) for a in permutations(range(4))}
    return min(a for a in values if values[a] == max(values.values()))


def probe(t, slots, truth, lines, concentrated=None):
    rewards, bits = [], []
    for j, w in enumerate(WORDS):
        examples = iter(slots[w][288+8*t:296+8*t])
        row = []
        for i in range(4):
            n = 2 if concentrated is None else 1+4*int(i == concentrated[j])
            values = [gh['x'](next(examples)) for _ in range(n)]
            successes = [gh['label'](x, lines[i, w]) == gh['label'](x, truth[w]) for x in values]
            bits.extend(successes)
            row.append(Fraction(sum(successes), n))
        rewards.append(row)
    return rewards, format(gh['bits'](bits), '08x')


def add(left, right, multiplier=1):
    return tuple(x+multiplier*y for x, y in zip(left, right))


def calculate(seed, world):
    slots = {w: Random(f'gw-input-{seed}-{w}').sample(range(512), 441) for w in WORDS}
    truth = {w: gh['target'](seed, w) for w in WORDS}
    rank = Random(f'gw-focus-{seed}').sample(WORDS, 4)
    rare = Random(f'gw-rare-{seed}').choice(WORDS)
    lines = {(j, w): (0,)*9 for j in range(4) for w in WORDS}
    scores = {a: [[0]*4 for _ in WORDS] for a in ARMS[3:]}
    own = {a: {w: (0,)*9 for w in WORDS} for a in ARMS}
    for t in range(3):
        owners = [rank.index(w) for w in WORDS]
        if world == 'turn':
            owners = [(j+t) % 4 for j in owners]
        elif t and world == 'double':
            owners = [0 if i == 1 else i for i in owners]
        rng = Random(f'gw-frame-{seed}-{t}')
        order = [(j, rng.choice((-1, 1))) for j in rng.sample(range(9), 9)]
        if not gt['calibration'](seed, order, False, False):
            raise ArithmeticError('lost frame')
        prices = {}
        for (i, w), previous in lines.items():
            rule = truth[w] if i == owners[WORDS.index(w)] else gh['x'](
                Random(f'gw-other-{seed}-{"ABCD"[i]}-{w}').randrange(512))
            shift = 24*(4*t+i)
            learned = gh['learn'](slots[w][shift:shift+24], rule)
            lines[i, w] = add(previous, learned, 4**t)
            moved = gt['transform'](lines[i, w], order)
            prices[i, w] = len(wire(['gm-linear-1', [[w, moved]]]))
        begin = 357+t*28
        decks = {w: iter(slots[w][begin:begin+28]) for w in WORDS}
        tasks = [(w, gh['x'](next(decks[w]))) for w in WORDS for _ in range(6)]
        for w in WORDS:
            tasks.extend((q, gh['x'](next(decks[q]))) for _ in range(18 if w == rare else 2) for q in WORDS if q != w)
        focus = choice(scores['concentrated']) if t else None
        fair, first = probe(t, slots, truth, lines)
        biased, second = probe(t, slots, truth, lines, focus)
        plans, paths, costs = [], [], []
        for a in ARMS:
            if a in scores:
                feedback = biased if a == 'concentrated' else fair
                memory = 0 if a == 'current' else 1 if a == 'sum' else Fraction(1, 2)
                scores[a] = [[x*memory+y for x, y in zip(row, rewards)]
                             for row, rewards in zip(scores[a], feedback)]
                selected = choice(scores[a], a == 'free')
                paths.append(''.join(map(str, selected)))
                offers = [(j, w) for j, w in zip(selected, WORDS)]
            else:
                offers = [] if a == 'local' else list(lines)
                for j, w in enumerate(WORDS):
                    n = 10+int((j-t) % 4 < 2) if a == 'local' else 5
                    k = 312+11*t
                    own[a][w] = add(own[a][w], gh['learn'](slots[w][k:k+n], truth[w]))
            costs.append(sum(prices[k] for k in offers))
            contracts = {key: (lines[key], ()) for key in offers}
            # Both all-import controls already have five or more local examples.
            mode = 'gh' if a in ('all_gh', 'all_gt') else 'uniform'
            plans.append(gp['predict'](gp['views'](mode, own[a], contracts), tasks))
            for w in WORDS:
                k = 345+4*t
                own[a][w] = add(own[a][w], gh['learn'](slots[w][k:k+4], truth[w]))
        plans.append(gp['predict'](gp['views']('uniform', own['selected'], contracts), tasks))
        posts = []
        for key in offers:
            rest = {k: v for k, v in contracts.items() if k != key}
            posts.append(gp['predict'](gp['views']('uniform', own['selected'], rest), tasks))
        masks = gp['masks']((None, truth, tasks), plans)
        row = [seed, world, t, WORDS.index(rare), ''.join(map(str, owners)), [first, second], paths, costs, masks]
        yield row, plans, posts


def reconstruct():
    rows, plans, posts, summary = [], [], [], {}
    for seed in range(22640, 22768):
        for world in WORLDS:
            for row, answers, after in calculate(seed, world):
                rows.append(row)
                plans.append(answers)
                posts.append(after)
    for world in WORLDS:
        group = [r for r in rows if r[1] == world]
        triples = [[[int(v[6:], 16).bit_count() for v in r[8]] for r in group if r[2] == t] for t in range(3)]
        periods = [list(map(sum, zip(*series))) for series in triples]
        late = [[a+b for a, b in zip(x, y)] for x, y in zip(*triples[1:])]
        rare = [sum(((int(r[8][a][:6], 16) >> (6*r[3])) & 63).bit_count() for r in group if r[2])
                for a in range(len(ARMS)+1)]
        changes = {a: gh['diff']([v[7]-v[i] for v in late]) for i, a in enumerate(ARMS[:-1])}
        summary[world] = dict(triples=periods, rare=rare, diffs=changes,
                              passed=rare[7] >= rare[6] and all(min(d, w-l) > 0 for d, w, l, *_ in changes.values()))
    return dict(schema='vw-gw-1', arms=ARMS, budget=42, costs=dict(each_donor=96, later=16),
                fields=['seed', 'world', 'period', 'rare', 'focus', 'trials', 'allocation', 'bytes', 'masks'],
                rows=rows, summary=summary, replay=digest(wire(plans)),
                isolated=digest(wire([p[7:] for p in plans])), removed=digest(wire(posts)),
                passed=all(summary[w]['passed'] for w in ('stable', 'turn')))


def verify():
    raw = Path(__file__).with_name('roles11gw.json').read_bytes()
    if raw != wire(reconstruct())+b'\n' or digest(raw) != PIN:
        raise ValueError('inconsistent GW evidence')
    print('GW: all evolving roles, probe choices, charges, uses and withdrawals agree')


if __name__ == '__main__':
    verify()
