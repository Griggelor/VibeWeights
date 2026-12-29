"""Adapt GG2 after closing each workshop. Assessment choices never enter the fit."""
from collections import deque
from dataclasses import replace
from random import Random
import sys

from vibeweights import adapt11gn as gn
from vibeweights.assess11fa import encode, pin

if __package__:
    from . import syllabus11gk as gk
else:
    import syllabus11gk as gk

gg, ft = gk.gg, gk.ft
ARMS, WORDS = gn.ARMS, gk.WORDS
SERIES = range(32)
WORLDS = ('narrow', 'wide', 'switch')


def distribution(series, stage, world):
    if world not in WORLDS:
        raise ValueError('unknown distribution')
    wide = (bool(series % 2) != (stage >= 8)) if world == 'switch' else world == 'wide'
    return ('wide', 80) if wide else ('old', 35)


def case(seed, i, regime, exam):
    base, threshold = regime
    word = WORDS[i % 4]
    event = gg.scene(seed, word, i//4, i, base, exam)
    rng = Random(f'gn-mask-{seed}-{i}-{exam}')
    mask = tuple(tuple(rng.randrange(100) < threshold for _ in range(5)) for _ in gg.ACTIONS)
    return replace(event, visibility=mask)


def observed(school, seed, regime, indices):
    data = []
    for i in indices:
        word = WORDS[i % 4]
        event = case(seed, i, regime, False)
        action = gg.question(seed, word, i//4)
        _, r = gg.apply(school, gg.roles(seed)[event.anchor], event, action, False)
        data.append((word, action, r))
    return tuple(data)


def prepare(copies, series, world, head):
    prior = gn.Fit()
    window = deque(maxlen=4)
    for stage in range(16):
        seed = 15249+16*series+stage
        regime = distribution(series, stage, world)
        school = ft.bind(copies[seed % 2], ['gn', seed, world])
        history = observed(school, seed, regime, range(24))
        latest = gn.Fit()
        for block in window:
            latest = latest.plus(block)
        cumulative, recent = prior.coefficients(), latest.coefficients()
        weights = gn.predict(head, history, cumulative, recent)
        # Close all arms before revealing any new target.
        yield gg.job(weights), [seed, world, recent], cumulative
        targets = observed(school, seed, regime, range(24, 32))
        block = gn.update(history, targets, head)
        prior = prior.plus(block)
        window.append(block)


def evaluate(host, seed, world, plans):
    series, stage = divmod(seed-15249, 16)
    regime = distribution(series, stage, world)
    school = ft.bind(host, ['gn', seed, world])
    cases = [case(seed, i, regime, True) for i in range(8)]
    ft.require([c.hint for c in cases] == gg.HINTS, 'changed test order')
    outputs, assessed = [], {}
    for plan in plans:
        ft.require(len(plan) == 8 and plan[:4] == plan[4:], 'inconsistent actions')
        results = []
        for c, a in zip(cases, plan, strict=True):
            if (c, a) not in assessed:
                assessed[c, a] = gg.apply(school, gg.roles(seed)[c.anchor], c, a, True)
            results.append(assessed[c, a])
        right, shown = zip(*results, strict=True)
        picked = sum(gg.ACTIONS.index(a) << j for j, a in enumerate(plan[:4]))
        outputs.append((picked, right, sum(shown)))
    return gg.totals(outputs, [outputs[ARMS.index('fixed')]]*len(plans))


def summary(rows, series):
    result = {}
    for world in WORLDS:
        for half in (0, 1):
            totals = []
            for group in series:
                part = [r[3] for r in rows if r[1] == world and
                        divmod(r[0]-15249, 8)[0] == 2*group+half]
                ft.require(len(part) == 8, 'incomplete sequence')
                totals.append([sum(v[j][1] for v in part) for j in range(len(ARMS))])
            diffs = {}
            for i, arm in enumerate(ARMS[:-1]):
                d = [z[-1]-z[i] for z in totals]
                diffs[arm] = [sum(d), sum(v > 0 for v in d), sum(v < 0 for v in d), min(d), max(d)]
            result[f'{world}-{half}'] = dict(diffs=diffs, passed=all(
                d > 0 and w > l for d, w, l, _, _ in diffs.values()))
    return result


def run(series=SERIES):
    series = gg.validate(series, SERIES)
    copies = gg.hosts()
    before = [gg.fz.protected(h) for h in copies]
    head = gk.reference()
    jobs, rows, models = [], [], []
    for number in series:
        for world in WORLDS:
            for job, row, cumulative in prepare(copies, number, world, head):
                jobs.append(job)
                rows.append(row)
                models.append(cumulative)
    plans, replay, isolated = gg.restart(jobs)
    for row, choices in zip(rows, plans, strict=True):
        row.append(evaluate(copies[row[0] % 2], row[0], row[1], choices))
    ft.require(before == [gg.fz.protected(h) for h in copies], 'changed FH answer')
    result = summary(rows, series)
    return dict(schema='vw-gn-1', gg2=gk.HEAD_ID, cumulative=pin(encode(models)),
                teaching_contacts=48, delayed_contacts=16, exam_contacts=16,
                arms=ARMS, replay=replay, isolated=isolated,
                fields=['choices', 'right', 'visible', 'gained', 'dropped'],
                rows=rows, summary=result, passed=result['switch-1']['passed'])


if __name__ == '__main__':
    if sys.argv[1:]:
        raise SystemExit('usage: adapt11gn.py')
    print(encode(run()).decode())
