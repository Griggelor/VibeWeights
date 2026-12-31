"""Reconstruct the twelve provenance conditions from IS rules, without learner code."""
from functools import lru_cache
from hashlib import sha256
import json
from math import sumprod
from pathlib import Path
from random import Random
import runpy

HERE = Path(__file__).resolve().parent
r = runpy.run_path(str(HERE/'verify_is.py'))
W, wire, digest, normal, axis, rate, sign = (r[key] for key in ('W', 'wire', 'digest', 'normal', 'axis', 'rate', 'sign'))
MODES = 'none one two four bad1 bad2 bad4 pair copies family aligned hidden'.split()
BASE = 'e9f43817662336d4ac95a7cf8880d4cc689e0b9d0e5cf07507e7e361ee78bbfa'


def check(ok, label):
    if not ok:
        raise ValueError('IZ mismatch in '+label)


def calibration():
    raw = (HERE/'is.json').read_bytes()
    check(sha256(raw).hexdigest() == BASE, 'base')
    obj = json.loads(raw)
    return obj['gates'], obj['motion'], obj['control']


@lru_cache(maxsize=256)
def school(seed, w):
    lesson = r['course'](seed, w, 9, 'flat', False, False)
    first, _, seen, base, _, _, _, exam, old, more, probes = lesson
    reserved = Random(f'is-slots-{seed}-{w}').sample(range(512), 256)
    slots = sorted(set(range(512)).difference(reserved))
    Random(f'iz-slots-{seed}-{w}').shuffle(slots)
    points = [tuple(1 if i == '1' else -1 for i in reversed(f'{j:09b}')) for j in slots]
    used = exam+old+more+probes+tuple(x for x, _ in first+seen)+tuple(points)
    check(len(set(used)) == len(used), 'overlap')
    rng = Random(f'iz-false-{seed}-{w}')
    errors = [tuple(rng.choice([-1, 1])*rng.randrange(1, 8) for _ in range(9)) for _ in range(4)]
    def learn(i, rule):
        return axis(r['lessons'](points[i*64:(i+1)*64], rule))
    good = [learn(k, base) for k in range(4)]
    bad = [learn(k, errors[k]) for k in range(4)]
    same = [learn(k, errors[1]) for k in range(4)]
    return lesson, good, bad, same


def input_rows(mode, good, bad, same):
    if mode in ('none', 'one', 'two', 'four'):
        return good[:(0, 1, 2, 4)[MODES.index(mode)]]
    if mode in ('pair', 'copies'):
        return [good[0]]+[bad[1]]*(1 if mode == 'pair' else 3)
    if mode in ('family', 'hidden'):
        return good[:1]+same[1:]
    if mode == 'aligned':
        return good
    indexes = {'bad1': (1,), 'bad2': (1, 2), 'bad4': range(4)}[mode]
    return [bad[j] if j in indexes else good[j] for j in range(4)]


def combine(records, deliveries, family):
    unique = list(dict.fromkeys(deliveries.values()))
    if not family:
        return unique, unique, (len(unique), 0)
    head = [deliveries[0]] if 0 in deliveries else []
    rest = list(dict.fromkeys(v for k, v in deliveries.items() if k != 0 and v not in head))
    if len(rest) < 2:
        return head+rest, head+rest, (len(head+rest), 0)
    q = tuple(map(sum, zip(*map(normal, rest), strict=True)))
    pool = head+([q] if any(q) else [])
    accepted = head+([q] if any(q) and rate(q, records) > 0 else [])
    return accepted, pool, (len(pool), len(pool)-len(accepted))


def exercise(seed, mode, budget, calibration):
    gates, motion, fixed = calibration
    plans = [{} for _ in range(11 if mode in ('copies', 'family') else 7)]
    names = [w for w in W for _ in range(6)]
    names += [w for omit in W for _ in range(6) for w in W if w != omit]+names
    records, goals, past, tests = [], {}, {}, {}
    for w in W:
        lesson, good, bad, same = school(seed, w)
        first, _, visits, start, end, _, rare, exam, old, more, _ = lesson
        first = first[:budget]
        donors = input_rows(mode, good, bad, same)
        offers = dict(enumerate(donors))
        known = mode in ('family', 'aligned')
        seen = first+tuple(v for v in visits if v[1] is not None)
        chosen, grouped, counts = combine(seen, offers, known)
        unique = list(dict.fromkeys(donors))
        trace = r['evidence'](first, donors, visits)[3]
        records.append((counts, trace))
        def output(rows, events=visits, errors=False):
            if errors:
                amounts = tuple(1000*int(rate(row, seen) > 0) for row in rows)
            else:
                amounts = r['credits'](gates, r['evidence'](first, rows, events)[0])
            design = r['transform'](first, rows, events, amounts)[0]
            return tuple(sumprod(z, fixed if errors else motion) for z in design)
        own = normal(axis(first))
        for x, y in seen[budget:]:
            own = r['proj'](own, tuple(y*v for v in x))
        mean = tuple(map(sum, zip(*map(normal, [axis(seen), *donors]), strict=True)))
        weights = [output(q) for q in (chosen, grouped, unique, donors)]
        weights += [own, mean, output(donors, errors=True)]
        if len(plans) == 11:
            if w == W[0]:
                paid = tuple(r['lessons'](more, end))
                for k in (1, 3, 0, 2):
                    del offers[k]
                    rows = combine(seen+paid, offers, known)[0]
                    weights.append(output(rows, visits+paid))
            else:
                weights.extend([weights[0]]*4)
        for plan, row in zip(plans, weights, strict=True):
            plan[w] = row
        goals[w], past[w], tests[w] = end, start, iter(exam+old)
    tasks = [(w, next(tests[w])) for w in names]
    answers = [[int(sign(plan[w], x) < 0) for w, x in tasks] for plan in plans]
    correct = [int(sign((goals if j < 96 else past)[w], x) < 0) for j, (w, x) in enumerate(tasks)]
    masks = [format(sum(int(a == b) << j for j, (a, b) in enumerate(zip(row, correct, strict=True))), '030x')
             for row in answers]
    return (seed, W.index(rare), [c for c, _ in records], masks, digest((records, plans))), answers, plans[0]


def verify(doc):
    cal = calibration()
    check(doc['schema'] == 'vw-crowd-1' and type(doc['published']) is int and not doc['published']
          and doc['arms'] == 'guard group unique is own mean mistakes'.split() and doc['base'] == BASE, 'schema')
    pair, n = {}, 0
    cells = [(b, mode) for b in (6, 2) for mode in MODES]
    for (budget, mode), (b, name, rows, checksum) in zip(cells, doc['groups'], strict=True):
        check((budget, mode) == (b, name), 'cell')
        expected = []
        for seed, row in zip(range(26648, 26712), rows, strict=True):
            summary, answers, primary = exercise(seed, mode, budget, cal)
            if mode == 'pair':
                pair[seed] = primary
            if mode == 'copies':
                check(primary == pair[seed], 'copy invariance')
            check(wire(summary) == wire(row), f'{seed} {budget} {mode}')
            n += len(answers)
            expected.append(answers)
        check(digest(expected) == checksum, 'standalone head')
    return n


def results(doc):
    """Report each stratum separately. Triple wins are paired within seed."""
    report = {}
    for budget, mode, rows, _ in doc['groups']:
        grades = {}
        scores = []
        for i, key in enumerate(doc['arms']):
            triples, single, rare, retained = [], 0, 0, 0
            for _, topic, _, masks, _ in rows:
                correct = int(masks[i], 16)
                triples.append(sum((correct >> j) & 7 == 7 for j in range(24, 96, 3)))
                single += (correct & ((1 << 24)-1)).bit_count()
                rare += ((correct >> (topic*6)) & 63).bit_count()
                retained += (correct >> 96).bit_count()
            scores.append(triples)
            pairs = list(zip(scores[0], triples, strict=True))
            grades[key] = dict(triples=sum(triples), single=single, rare=rare, retained=retained,
                               wins=sum(a > b for a, b in pairs), losses=sum(a < b for a, b in pairs))
        grades['rejected'] = sum(n for row in rows for _, n in row[2])
        report[f'{budget}/{mode}'] = grades
    return report


if __name__ == '__main__':
    document = json.loads((HERE/'iz.json').read_bytes())
    print('IZ', verify(document), 'heads verified')
    for cell, grades in results(document).items():
        print(cell, [grades[key]['triples'] for key in document['arms']], grades['guard'], grades['rejected'])
