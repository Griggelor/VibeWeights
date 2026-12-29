"""Rebuild the GE gap experiment from fresh seeds, independently of FT and NumPy."""
from collections import Counter
from pathlib import Path
from random import Random
import runpy

ge = runpy.run_path(str(Path(__file__).with_name('verify_ge.py')))
gd, wire, digest = ge['gd'], ge['wire'], ge['digest']
WORDS, TIMES, ACTIONS = gd['WORDS'], gd['TIMES'], gd['ACTIONS']
ARMS = (*gd['ARMS'], 'explore', 'full', 'swapped', 'positive', 'simple', 'selected')
PIN = '012cd0ec415b8a04a728bb8a6fe35fd3852cb0795f72e65b53918cc2b4731ccf'


def preferences(seed):
    rng = Random(f'ge-prior-{seed}')
    return [rng.randrange(2) for _ in WORDS]


def lessons(seed, stream, indices, prior):
    scene = Random(f'bridge-scene-{seed}-{stream}')
    choice = Random(f'bridge-choice-{seed}-{stream}')
    records = []
    for i in indices:
        hot = (prior[i]+(scene.randrange(8) == 0)) % 2
        r = [0 if not scene.randrange(4) else 3 if a == hot else 1 for a in range(2)]
        a = choice.randrange(2)
        records.append((WORDS[i]+' '+TIMES[i//2], ACTIONS[a], r[a]))
    return records


def sender(seed, world, key):
    draws = Random(f'bridge-correlation-{seed}-{key}')
    percent = (2, 8)[draws.randrange(2)]
    if world == 'independent':
        percent = 5
    shifted = [(v+(draws.randrange(10) >= percent)) % 2 for v in preferences(seed)]
    totals = [0]*4
    for context, a, r in lessons(seed, key, list(range(4))*8, shifted):
        totals[WORDS.index(context.split()[0])] += r*(-1)**ACTIONS.index(a)
    return totals


def receiver(seed, model):
    gap, *known = Random(f'bridge-gap-{seed}').sample(range(4), 4)
    cached, direct = known*6, known*4+known[:2]+[gap]*4
    prior = preferences(seed)
    responses = lessons(seed, 'own', cached, prior)
    alternate = lessons(seed, 'own', direct, prior)
    tally = Counter()
    for text, action, score in responses[6:]:
        if score:
            i = WORDS.index(text.split()[0])
            tally[i] += (-1)**(ACTIONS.index(action)+(score == 1))

    def predict(history):
        predictions = [gd['scores'](history, TIMES[1-j//2]+' '+w, model) for j, w in enumerate(WORDS)]
        return [[int(scores[a] < 0) for scores in predictions] for a in gd['ARMS']]
    all_local = predict(responses)
    all_local.append(predict(alternate)[gd['ARMS'].index('vote')])
    return gap, all_local, tally


def trial(seed, world, cache):
    gap, local, tally = cache
    senders = [sender(seed, world, k) for k in ('A', 'B')]
    code = bytes(v for w in senders for i, x in enumerate(w) for v in (i, x+24)).hex()

    def compare(weights):
        notes = [x*tally[i] > 0 for i, x in enumerate(weights) if abs(tally[i]) > 1 and x]
        return [notes.count(True), notes.count(False)]

    def calibrated(offers, allow_negative):
        net = 0
        for source in offers:
            good, bad = compare(source)
            if good-bad >= 2:
                net += source[gap]
            if allow_negative and bad-good >= 2:
                net -= source[gap]
        return net

    evidence = list(map(compare, senders))
    margins = [g-b for g, b in evidence]
    strongest = sum(w[gap] for w, m in zip(senders, margins) if m > 0 and m == max(margins))
    weights = [sum(w[gap] for w in senders), calibrated([w[::-1] for w in senders], True),
               calibrated(senders, False), strongest, calibrated(senders, True)]
    choices = local.copy()
    for value in weights:
        target = local[ARMS.index('vote')].copy()
        target[gap] = int(value < 0)
        choices.append(target)
    plans = [[ACTIONS[j] for j in c]*4 for c in choices]
    outcome = ge['audit'](plans, 'vote', list(ge['stream'](seed, 'exam')))
    return [seed, world, gap, code, evidence, weights, *outcome], plans


def stats(d):
    return [sum(d), sum(v > 0 for v in d), sum(v < 0 for v in d), min(d), max(d), sum(x*x for x in d)]


def summarize(rows):
    results, changes = {}, []
    for world in ('shared', 'independent'):
        gap = [[] for _ in ARMS]
        familiar = [0]*len(ARMS)
        gained = dropped = 0
        for row in rows:
            if row[1] != world:
                continue
            for j, mask in enumerate(row[8]):
                hits = {k for k in range(80) if int(mask, 16) >> k & 1}
                fresh = sum((k//5) % 4 == row[2] for k in hits)
                gap[j].append(fresh)
                familiar[j] += len(hits)-fresh
            gained += int(row[9], 16).bit_count()
            dropped += int(row[10], 16).bit_count()
        differences = {arm: [a-b for a, b in zip(gap[-1], scores, strict=True)]
                       for arm, scores in zip(ARMS[:-1], gap[:-1], strict=True)}
        changes.append(differences['vote'])
        results[world] = dict(gap=list(map(sum, gap)), known=familiar, gained=gained, dropped=dropped,
                              diffs={a: stats(d) for a, d in differences.items()})
    paired = stats([x-y for x, y in zip(*changes, strict=True)])
    fails = [arm for arm, (d, w, l, *_) in results['shared']['diffs'].items() if min(d, w-l) <= 0]
    return results, paired, paired[0] > 0 and not set(fails)-{'explore'}, paired[0] > 0 and not fails


def reconstruct():
    model = gd['train']()
    reference = gd['calculate'](model)
    if digest(wire(model)+b'\n') != gd['MODEL'] or digest(wire(reference)+b'\n') != gd['REPORT']:
        raise ValueError('inconsistent reference')
    rows, plans = [], []
    for seed in range(14033, 14545):
        cache = receiver(seed, model)
        for world in ('shared', 'independent'):
            row, decisions = trial(seed, world, cache)
            rows.append(row)
            plans.append(decisions)
    totals, contrast, main, overall = summarize(rows)
    return dict(schema='vw-ge-bridge-1', arms=ARMS, basis='vote', gd=gd['REPORT'],
                fields=['seed', 'world', 'gap', 'packets', 'evidence', 'weights', 'choices',
                        'possible', 'hits', 'gained', 'dropped'],
                cost=dict(each_donor=64, own=36, payload=16, exam=32),
                replay=digest(wire(plans)), isolated=digest(wire([[p[-1]] for p in plans])),
                rows=rows, summary=totals, paired=contrast, passed=main,
                beats_exploration_too=overall)


def verify():
    raw = Path(__file__).with_name('bridge11ge.json').read_bytes()
    if raw != wire(reconstruct())+b'\n' or digest(raw) != PIN:
        raise ValueError('inconsistent GE bridge evidence')
    print('GE bridge: 512 pairs, 229376 decisions, source evidence, use sets and digests agree')


if __name__ == '__main__':
    verify()
