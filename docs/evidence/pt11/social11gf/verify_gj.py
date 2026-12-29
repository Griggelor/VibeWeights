"""Re-evaluate branch utility by replacing one route at a time."""
from itertools import combinations
from pathlib import Path
from random import Random
import runpy

gh = runpy.run_path(str(Path(__file__).with_name('verify_gh.py')))
WORDS, wire, digest, label = (gh[k] for k in ('WORDS', 'wire', 'digest', 'label'))
ARMS = ['local', 'local_split', 'merged', 'split', 'shuffle', 'solo', 'joint']
PIN = 'e663f76565a5fa18dac68786eb59a19903fd0fd6b068658ba1fc9744642e45af'


def train(seed, world, period, w, c, data, i):
    truth = gh['target'](seed, w)
    order = Random(f'gj-focus-{seed}').sample(WORDS, 4)
    if i != 4 and w not in [order[i], order[(i+1) % 4]]:
        truth = gh['x'](Random(f'gj-skill-{seed}-{i}-{w}').randrange(512))
    elif (world == 'change' and c == 1 and period == 1
          and w in Random(f'gj-change-{seed}').sample(WORDS, 2)):
        truth = tuple(-n for n in truth)
    first = i*32
    return gh['learn'](data[first+c:first+(6 if i == 4 else 32):2], truth)


def cells(seed, world, period, w, slots):
    # Independently tabulate every combination of active siblings, including
    # profiles absent from the reported run.
    single = [[train(seed, world, period, w, c, slots, i) for i in range(5)] for c in (0, 1)]
    joint = [tuple(a+b for a, b in zip(left, right)) for left, right in zip(*single)]
    result = []
    for c, split in enumerate(single):
        truth = gh['target'](seed, w)
        if (world == 'change' and period == 1 and c and
                w in Random(f'gj-change-{seed}').sample(WORDS, 2)):
            truth = [-q for q in truth]
        # GJ has distinct origins. Tabulate the two additive alternatives
        # of each line once, then combine all 16 profiles.
        base = gh['route'](split[-1], (), ())
        models = [[gh['route'](split[-1], [member], [0]) for member in population[:4]]
                  for population in (joint, split)]
        table = []
        for pattern in range(16):
            rows = [models[(pattern >> i) & 1][i] for i in range(4)]
            table.append([sum(col)-3*own for col, own in zip(zip(*rows), base)])
        result.append((truth, split, joint, table))
    return result


def submask(state, word):
    return sum(((state >> (4*i+word)) & 1) << i for i in range(4))


def active(state, deltas):
    return gh['bits'](d > 0 or (d == 0 and state >> i & 1) for i, d in enumerate(deltas))


def period_run(seed, world, period, prior, solo, data):
    pools = [slots[170*period:170*(period+1)] for slots in data]
    heads = [cells(seed, world, period, w, pool) for w, pool in zip(WORDS, pools)]
    trial, exam = [], []
    for first, repeats, group in ((134, 4, trial), (146, 8, exam)):
        it = [iter(pool[first:]) for pool in pools]
        for j in range(repeats):
            for a, b in combinations(range(4), 2):
                for w, c in ((a, j % 2), (b, 1-j % 2)):
                    x = gh['x'](next(it[w]))
                    truth, split, joint, table = heads[w][c]
                    group.append((w, x, label(x, truth), split, joint, table))
    good = [label(x, table[submask(prior, w)]) == y for w, x, y, _, _, table in trial]
    effects = []
    for bit in range(16):
        i, word = divmod(bit, 4)
        together = alone = 0
        mask = submask(prior, word)
        for t, (w, x, y, split, joint, table) in enumerate(trial):
            if w == word:
                when_on = label(x, table[mask | (1 << i)]) == y
                when_off = label(x, table[mask & ~(1 << i)]) == y
                together += int(when_on and good[t ^ 1]) - int(when_off and good[t ^ 1])
                alone += (label(x, split[i]) == y) - (label(x, joint[i]) == y)
        effects.append([together, alone])
    selected = active(prior, [a for a, b in effects])
    independent = active(solo, [b for a, b in effects])
    keys = [(s, w) for s in 'ABCD' for w in sorted(WORDS)]
    def external(state):
        return gh['bits'](state >> (4*i+WORDS.index(w)) & 1 for i in range(4) for w in sorted(WORDS))
    idx = Random(f'gj-shuffle-{seed}-{period}').sample(range(16), selected.bit_count())
    random = sum(1 << (4*(k//4)+WORDS.index(keys[k][1])) for k in idx)
    designs = [external(k) for k in (prior, selected, independent, random)]
    ordered = [effects[4*i+WORDS.index(w)] for i in range(4) for w in sorted(WORDS)]
    answers = []
    for w, x, y, split, joint, table in exam:
        outputs = [label(x, joint[-1]), label(x, split[-1])]
        outputs.extend(label(x, table[submask(k, w)]) for k in (0, 65535, random, independent, selected))
        answers.append(outputs)
    hits = []
    for choices in zip(*answers):
        success = [v == item[2] for v, item in zip(choices, exam)]
        hits.append(gh['bits'](a and b for a, b in zip(success[::2], success[1::2])))
    swaps = [(selected & ~prior).bit_count(), (prior & ~selected).bit_count()]
    row = [seed, world, period, designs, swaps, ordered, [format(h, '012x') for h in hits],
           (hits[-1] & ~hits[2]).bit_count(), (hits[2] & ~hits[-1]).bit_count()]
    return row, [plan[-1] for plan in answers], selected, independent


def reconstruct():
    rows, plans, results = [], [], {}
    for seed in range(21000, 21096):
        data = [Random(f'gj-order-{seed}-{w}').sample(range(512), 510) for w in WORDS]
        for world in ('stable', 'change'):
            prior = alone = 0
            for period in range(3):
                row, plan, prior, alone = period_run(seed, world, period, prior, alone, data)
                rows.append(row)
                plans.append(plan)
    for world in ('stable', 'change'):
        group = [r for r in rows if r[1] == world]
        counts = [[int(v, 16).bit_count() for v in r[6]] for r in group]
        totals = [[sum(col[i:i+3]) for i in range(0, len(group), 3)] for col in zip(*counts)]
        diffs = {a: gh['diff']([x-y for x, y in zip(totals[-1], base)])
                 for a, base in zip(ARMS, totals[:-1])}
        periods = [list(map(sum, zip(*counts[k::3]))) for k in range(3)]
        changes = [list(map(sum, zip(*(r[4] for r in group if r[2] == k)))) for k in range(3)]
        results[world] = dict(diffs=diffs, periods=periods, switches=changes,
                              gained=sum(r[7] for r in group), dropped=sum(r[8] for r in group),
                              passed=all(min(d, w-l) > 0 for d, w, l, *_ in diffs.values()))
    return dict(schema='vw-gj-1', arms=ARMS, cost=dict(each_line=128, own=24, trial=48),
                fields=['seed', 'world', 'period', 'splits', 'changes', 'advantages', 'pairs', 'gained', 'dropped'],
                rows=rows, replay=digest(wire(plans)), summary=results, passed=all(v['passed'] for v in results.values()))


def verify():
    raw = Path(__file__).with_name('branches11gj.json').read_bytes()
    if raw != wire(reconstruct())+b'\n' or digest(raw) != PIN:
        raise ValueError('inconsistent GJ evidence')
    print('GJ: 576 periods, 9216 local evaluations, 193536 joint choices and digests agree')


if __name__ == '__main__':
    verify()
