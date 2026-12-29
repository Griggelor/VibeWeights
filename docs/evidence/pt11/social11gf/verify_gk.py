"""Recompute the lesson policy from actually chosen labels with rational arithmetic."""
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
from random import Random
import runpy

gg = runpy.run_path(str(Path(__file__).with_name('verify_gg2.py')))
WORDS, ACTIONS, wire = gg['WORDS'], gg['ACTIONS'], gg['wire']
ARMS = ('targeted', 'uniform', 'uncertain', 'weighted', 'blind', 'learned')
WORLDS = ('masked', 'both')
PIN = 'ee6770b08532c6ebaca6beb96643f643dc8412e66446b1e45e167d10dce3d1ed'


def bin_id(n, forecast):
    return sum(4 for k in (1, 2, 4) if n >= k)+sum(abs(forecast) >= q for q in (250000, 500000, 750000))


def fit(head):
    cells = [[] for _ in range(16)]
    for seed in range(14865, 15057):
        for world in WORLDS:
            data = gg['history'](seed, world, 8)
            probes = {w: [] for w in WORDS}
            draws = Random(f'gk-target-{seed}')
            for i, w in enumerate(WORDS*2):
                a = draws.randrange(2)
                y = gg['outcomes'](seed, w, i//4, world, True)[a][1]
                probes[w].append((a, y))
            for w in WORDS:
                scores = [gg['score'](head, data[:n*4], w) for n in range(9)]
                for n, (old, new) in enumerate(zip(scores, scores[1:])):
                    for a, y in probes[w]:
                        coefficient = 2*((a == (new < 0))-(a == (old < 0)))
                        cells[bin_id(n, old)].append(coefficient*(y-1))
    policy = []
    for i, values in enumerate(cells):
        group = sum(cells[4*(i//4):4*(i//4)+4], [])
        prior = F(sum(group), len(group) or 1)
        policy.append(round(1000000*(sum(values)+32*prior)/(len(values)+32)))
    return policy


def choose(policy, head, lessons, demand, arm='learned'):
    if arm == 'targeted':
        order = [w for w, _, _ in lessons[:6]]
        missing = next(w for w in WORDS if w not in order)
        return ([missing]*4+order[:4])[len(lessons)-6]
    ranks = []
    for j, word in enumerate(WORDS):
        n = sum(w == word for w, _, _ in lessons)
        forecast = gg['score'](head, lessons, word)
        if arm == 'uniform':
            value = -n
        elif arm in ('weighted', 'uncertain'):
            value = F(demand[j] if arm == 'weighted' else 1, abs(forecast)+1000000)
        else:
            value = policy[bin_id(n, forecast)]*(demand[j] if arm == 'learned' else 1)
        ranks.append((-value, n, j))
    return WORDS[min(ranks)[2]]


def trial(seed, world, skew, head, policy):
    gap, *known = Random(f'gk-gap-{seed}').sample(WORDS, 4)
    demand = Random(f'gk-need-{seed}').sample([1, 1, 2, 4], 4) if skew else [2]*4
    first = [gg['lesson'](seed, world, w, i//3) for i, w in enumerate(known*2)]
    order = [w for w, n in zip(WORDS, demand) for _ in range(n)]
    def test(data):
        return [ACTIONS[int(gg['score'](head, data, w) < 0)] for w in order]
    paths, plans = [], [test(first)]
    for arm in ARMS:
        data, path = first.copy(), ''
        for _ in range(8):
            w = choose(policy, head, data, demand, arm)
            path += str(WORDS.index(w))
            data.append(gg['lesson'](seed, world, w, sum(u == w for u, _, _ in data)))
        paths.append(path)
        plans.append(test(data))
    totals, uses = gg['uses'](seed, world, order, plans)
    for row, actual in zip(totals, uses, strict=True):
        row[3:] = [sum(order[i] == gap for i, _, _ in actual), len(actual-uses[0]), len(uses[0]-actual)]
    return [seed, world+('-skew' if skew else '-flat'), WORDS.index(gap), demand, paths,
            totals[0], totals[1:]], plans


def reconstruct():
    head = gg['fit']()
    model = fit(head)
    rows, plans = [], []
    for seed in range(15057, 15249):
        for world in WORLDS:
            for skew in (False, True):
                row, plan = trial(seed, world, skew, head, model)
                rows.append(row)
                plans.append(plan)
    result = gg['summarize'](rows, [r[1] for r in rows[:4]], ARMS)
    return dict(schema='vw-gk-1', gg2=gg['PIN'], model=model, arms=ARMS,
                replay=gg['digest'](plans), isolated=gg['digest']([[a[-1]] for a in plans]),
                calibration_contacts=30720, exam_contacts=16, teaching_contacts=28,
                fields=['choices', 'right', 'visible', 'gap', 'gained', 'dropped'],
                rows=rows, summary=result, passed=all(result[w+'-skew']['passed'] for w in WORLDS))


def verify():
    raw = Path(__file__).with_name('syllabus11gk.json').read_bytes()
    if raw != wire(reconstruct())+b'\n' or sha256(raw).hexdigest() != PIN:
        raise ValueError('inconsistent GK evidence')
    print('GK: 36864 lesson choices, 43008 exam decisions and original uses verified')


if __name__ == '__main__':
    verify()
