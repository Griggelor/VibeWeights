"""Reconstruct GN corrections from each eligible past workshop using exact fractions."""
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from random import Random
import runpy

gg = runpy.run_path(str(Path(__file__).with_name('verify_gg2.py')))
WORDS, ACTIONS, wire = gg['WORDS'], gg['ACTIONS'], gg['wire']
ARMS = ('vote', 'threshold', 'smooth', 'fixed', 'cumulative', 'recent')
WORLDS = ('narrow', 'wide', 'switch')
PIN = 'acdee18006aaf82dd032a0a2bdcbc50a22a17ca401b826654eb3091a37b7deb1'


def outcomes(seed, i, wide, exam):
    base = gg['outcomes'](seed, WORDS[i % 4], i//4, 'wide' if wide else 'old', exam)
    rng = Random(f'gn-mask-{seed}-{i}-{exam}')
    result = []
    for n, _ in base:
        flags = [rng.randrange(100) < (80 if wide else 35) for _ in range(5)]
        result.append((n, sum(flags[:n])))
    return result


def episode(seed, wide, head, blocks):
    rows = []
    for i in range(32):
        w = WORDS[i % 4]
        a = Random(f'gg2-ask-{seed}-{w}-{i//4}').randrange(2)
        visible = outcomes(seed, i, wide, False)[a][1]
        rows.append((w, ACTIONS[a], visible))
    trained = rows[:24]
    fixed = {w: gg['score'](head, trained, w) for w in WORDS}
    vectors = {w: [sum((-1)**ACTIONS.index(a) for key, a, r in trained if key == w and r == k)
                   for k in range(6)] for w in WORDS}
    def solve(groups):
        return gg['solve'](sum(groups, []), scale=1, penalty=24) if groups else [0]*6
    recent, cumulative = solve(blocks[-4:]), solve(blocks)
    def direction(w, coeff):
        raw = sum(v*x for v, x in zip(vectors[w], coeff, strict=True))
        return fixed[w]+raw
    values = []
    for word in WORDS:
        vote, threshold, _, _, smooth, fixed_value = gg['scores'](head, trained, word)
        values.append([vote, threshold, smooth, fixed_value, direction(word, cumulative),
                       direction(word, recent)])
    targets = [(vectors[w], (-1)**ACTIONS.index(a)*(2*r-2)-Fraction(fixed[w], 1000000))
               for w, a, r in rows[24:]]
    return values, targets, recent, cumulative


def evaluate(seed, wide, scores):
    tests = [outcomes(seed, i, wide, True) for i in range(8)]
    plans, masks, observed = [], [], []
    for values in zip(*scores, strict=True):
        actions = [int(x < 0) for x in values]*2
        plans.append([ACTIONS[a] for a in actions])
        masks.append({(j, a, i) for j, a in enumerate(actions) for i in range(tests[j][a][0])})
        observed.append(sum(tests[j][a][1] for j, a in enumerate(actions)))
    totals = []
    for j, plan in enumerate(plans):
        bits = sum(ACTIONS.index(a) << i for i, a in enumerate(plan[:4]))
        totals.append([bits, len(masks[j]), observed[j], len(masks[j]-masks[3]), len(masks[3]-masks[j])])
    return totals, plans


def reconstruct():
    head = gg['fit']()
    cumulative, rows, plans = [], [], []
    groups = []
    for series in range(32):
        for world in WORLDS:
            blocks = []
            for half in range(2):
                wide = world == 'wide' or (world == 'switch' and half != series % 2)
                totals = [0]*len(ARMS)
                for i in range(8):
                    seed = 15249+series*16+half*8+i
                    values, block, window, all_past = episode(seed, wide, head, blocks)
                    measured, plan = evaluate(seed, wide, values)
                    blocks.append(block)
                    cumulative.append(all_past)
                    plans.append(plan)
                    rows.append([seed, world, window, measured])
                    for j, m in enumerate(measured):
                        totals[j] += m[1]
                groups.append([series, f'{world}-{half}', [[0, t] for t in totals]])
    result = gg['summarize'](groups, [r[1] for r in groups[:6]], ARMS)
    return dict(schema='vw-gn-1', gg2=gg['PIN'], cumulative=gg['digest'](cumulative),
                teaching_contacts=48, delayed_contacts=16, exam_contacts=16,
                arms=ARMS, replay=gg['digest'](plans), isolated=gg['digest']([[p[-1]] for p in plans]),
                fields=['choices', 'right', 'visible', 'gained', 'dropped'],
                rows=rows, summary=result, passed=result['switch-1']['passed'])


def verify():
    raw = Path(__file__).with_name('adapt11gn.json').read_bytes()
    if raw != wire(reconstruct())+b'\n' or sha256(raw).hexdigest() != PIN:
        raise ValueError('inconsistent GN evidence')
    print('GN: 1536 closed workshops, 73728 decisions and all rolling corrections verified')


if __name__ == '__main__':
    verify()
