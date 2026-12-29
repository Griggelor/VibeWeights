"""GE replay from seeds using the independent GD reference and application sets."""
from collections import Counter
from pathlib import Path
from random import Random
import runpy

gd = runpy.run_path(str(Path(__file__).with_name('verify_gd.py')))
WORDS, ACTIONS, TIMES = gd['WORDS'], gd['ACTIONS'], gd['TIMES']
wire, digest = gd['wire'], gd['digest']
ARMS = (*gd['ARMS'], 'full', 'random', 'swapped', 'selected')
PIN = 'ff62270fab37b2cbf203d4a84c2b75fe9e5b2ef996524b8fa7334b3700c9e73a'


def stream(seed, stage, conflict=0):
    prior = Random(f'ge-prior-{seed}')
    preference = [prior.randrange(2) for _ in WORDS]
    if conflict:
        changed = Random(f'ge-shift-{stage}-{seed}').sample(range(4), 4)
        preference = [a ^ (i in changed[:conflict]) for i, a in enumerate(preference)]
    scene = Random(f'ge-draws-{stage}-{seed}')
    order = Random(f'ge-order-{stage}-{seed}')
    for i in range(32 if conflict else 16 if stage == 'exam' else 8):
        hot = preference[i % 4] ^ (scene.randrange(8) == 0)
        # FT uses three mentions for the frequent fact, one for the other.
        # The fifth application is always ambiguous and never yields a hit.
        truth = [scene.randrange(4) != 0 for _ in ACTIONS]
        uses = [0]*(3 if hot == 0 else 1) + [1]*(3 if hot == 1 else 1)
        slots = [{5*i+j for j, a in enumerate(uses) if a == k and truth[k]} for k in (0, 1)]
        yield i % 4, order.randrange(2), slots


def local(seed, model):
    blocks, history, cumulative = [], [], [0]*4
    for stage in range(4):
        for j, action, uses in stream(seed, stage):
            reward = len(uses[action])
            history.append((WORDS[j]+' '+TIMES[j//2], ACTIONS[action], reward))
            if stage and reward:
                cumulative[j] += (-1)**(action ^ (reward == 1))
        values = [gd['scores'](history, TIMES[1-j//2]+' '+word, model)
                  for j, word in enumerate(WORDS)]
        blocks.append(({a: [v[a] for v in values] for a in gd['ARMS']}, cumulative.copy()))
    return blocks


def learn(seed, conflict):
    weights = []
    for source in ('A', 'B'):
        sums = Counter()
        for j, a, uses in stream(seed, source, conflict):
            sums[j] += len(uses[a])*(-1)**a
        weights.append(sums)
    return weights


def factors(records, blocks):
    # Direct formula per contribution over every observed prefix. A negative
    # prefix irrevocably retires a contribution, even after later agreement.
    result = []
    for j, weight in records:
        signs = [b[1][j]*weight for b in blocks]
        result.append(0 if min(signs) < 0 else (2 if signs[-1] > 0 else 1))
    return result


def decide(values):
    return [ACTIONS[int(x < 0)] for x in values]*4


def merge(values, records, factors):
    updated = values.copy()
    for (j, weight), factor in zip(records, factors, strict=True):
        updated[j] += (weight * factor * 1_000_000)//16
    return decide(updated)


def mask(slots):
    return format(sum(2**j for j in slots), '020x')


def audit(plans, best, exam):
    outcomes, actions = [], ''
    possible = set.union(*(u for _, _, uses in exam for u in uses))
    for plan in plans:
        u = set.union(*(uses[ACTIONS.index(a)] for a, (_, _, uses) in zip(plan, exam, strict=True)))
        outcomes.append(u)
        actions += format(sum(1 << k for k, a in enumerate(plan[:4]) if a == ACTIONS[1]), 'x')
    prior, current = outcomes[ARMS.index(best)], outcomes[-1]
    return [actions, mask(possible), list(map(mask, outcomes)), mask(current-prior), mask(prior-current)]


def simulate(seed, conflict, blocks, best, n, donors):
    indices = sorted(range(4), key=lambda j: (abs(blocks[0][0][best][j]), WORDS[j]))[:n]
    received = [(j, weights[j]) for weights in donors for j in indices]
    inverted = [(j, weights[k]) for weights in donors for j, k in zip(indices, indices[::-1])]
    raw = ''.join(f'{j:02x}{v+24:02x}' for j, v in received)
    exam = list(stream(seed, 'exam'))
    rows, choices = [], []
    for stage in (1, 2):
        heads = blocks[stage][0]
        strength = factors(received, blocks[1:stage+1])
        arbitrary = list(strength)
        Random(f'ge-shuffle-{seed}-{stage}-{n}').shuffle(arbitrary)
        switched = factors(inverted, blocks[1:stage+1])
        plans = [decide(heads[arm]) for arm in gd['ARMS']]
        for packet, scales in ((received, [2]*(2*n)), (received, arbitrary),
                               (inverted, switched), (received, strength)):
            plans.append(merge(heads[best], packet, scales))
        choices.append(plans)
        rows.append([seed, conflict, 4*n, 16*(stage+1), raw, strength, *audit(plans, best, exam)])
    scales = factors(received, blocks[1:])
    removed, overlap = [], 0
    for i, value in enumerate(scales):
        without = scales.copy()
        without[i] = 0
        overlap += int(bool(value and scales[(i+n) % (2*n)]))
        removed.append(merge(blocks[-1][0][best], received, without))
    gone = scales.count(0)
    return rows, choices, [seed, conflict, 4*n, gone, len(scales)-gone, overlap], removed


def summarize(rows):
    groups = {}
    for row in rows:
        key = '-'.join(map(str, row[1:4]))
        groups.setdefault(key, []).append(row)
    result = {}
    for k, cases in groups.items():
        scores = [[int(t, 16).bit_count() for t in values] for values in zip(*(r[8] for r in cases))]
        diffs = {}
        for arm, totals in zip(ARMS[:-1], scores[:-1], strict=True):
            change = [x-y for x, y in zip(scores[-1], totals, strict=True)]
            wins, losses = sum(x > 0 for x in change), sum(x < 0 for x in change)
            diffs[arm] = [sum(change), wins, losses, min(change), max(change)]
        gained, dropped = [sum(int(r[i], 16).bit_count() for r in cases) for i in (-2, -1)]
        result[k] = dict(right=list(map(sum, scores)), gained=gained, dropped=dropped, diffs=diffs,
                         passed=all(min(delta, w-l) > 0 for delta, w, l, _, _ in diffs.values()))
    return result


def reconstruct():
    model = gd['train']()
    reference = gd['calculate'](model)
    if digest(wire(model)+b'\n') != gd['MODEL'] or digest(wire(reference)+b'\n') != gd['REPORT']:
        raise ValueError('inconsistent reference')
    final = reference['final']
    best = next(a for a in ('table', *gd['ARMS']) if final[a] == max(final.values()))
    rows, plans, checks, removed = [], [], [], []
    for seed in range(14001, 14033):
        blocks = local(seed, model)
        for conflicts in (1, 3):
            donors = learn(seed, conflicts)
            for n in (2, 4):
                pair, decisions, control, post = simulate(seed, conflicts, blocks, best, n, donors)
                rows.extend(pair)
                plans.extend(decisions)
                checks.append(control)
                removed.append(post)
    stats = summarize(rows)
    return dict(schema='vw-ge-1', arms=ARMS, basis=best, gd=gd['REPORT'], replay=digest(wire(plans)),
                isolated=digest(wire([[p[-1]] for p in plans])), post=digest(wire(removed)),
                fields=['seed', 'conflicts', 'bytes', 'contacts', 'packets', 'scales', 'choices',
                        'possible', 'hits', 'gained', 'dropped'],
                cost=dict(each_donor=64, exam=32, final_local=64), rows=rows,
                withdrawal_fields=['seed', 'conflicts', 'bytes', 'retired', 'manual', 'overlap'],
                withdrawals=checks, summary=stats, passed=all(g['passed'] for g in stats.values()))


def verify():
    raw = Path(__file__).with_name('transfer11ge.json').read_bytes()
    if raw != wire(reconstruct())+b'\n' or digest(raw) != PIN:
        raise ValueError('inconsistent GE evidence')
    print('GE: GD basis, 49152 decisions, paired use sets, 768 removals and digests agree')


if __name__ == '__main__':
    verify()
