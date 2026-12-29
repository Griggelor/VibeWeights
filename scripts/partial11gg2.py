"""One paid FT question. Partial observation is applied only after the actual uses."""
from dataclasses import dataclass
from random import Random
import sys

from vibeweights import partial11gg2 as gg
from vibeweights.assess11fa import encode
from vibeweights.meaning11ft import ACTIONS

if __package__:
    from . import partial11fz as fz
else:
    import partial11fz as fz

ft = fz.ft
WORDS = gg.WORDS
WORLDS = ('old', 'wide', 'masked', 'both')
STEPS = (8, 16, 24)
CALIBRATION = range(14545, 14737)
EXAM = range(14737, 14865)
HINTS = [fz.TIMES[1-j//2]+' '+w for j, w in enumerate(WORDS)]*2
ARMS = gg.ARMS


def validate(starts, allowed):
    if (type(starts) not in (tuple, list, range) or not starts
            or any(type(s) is not int or s not in allowed for s in starts)
            or len(set(starts)) != len(starts)):
        raise ValueError('invalid starts')
    return tuple(starts)


def roles(seed):
    return dict(zip(ft.ANCHORS, ft.fh.TERMS[::-1] if seed % 2 else ft.fh.TERMS, strict=True))


def hosts():
    return [ft.restore(ft.snapshot(reverse)) for reverse in (False, True)]


@dataclass(frozen=True)
class Case:
    anchor: str
    item: str
    hint: str
    hot: int
    truth: tuple
    sizes: tuple
    visibility: tuple

    def __post_init__(self):
        if (type(self.hot) is not int or self.hot not in (0, 1)
                or type(self.truth) is not tuple or len(self.truth) != 2
                or any(type(x) is not bool for x in self.truth)
                or type(self.sizes) is not tuple or len(self.sizes) != 2
                or any(type(x) is not int or not 1 <= x <= 5 for x in self.sizes)
                or self.sizes[self.hot] <= self.sizes[1-self.hot]
                or type(self.visibility) is not tuple or len(self.visibility) != 2
                or any(type(row) is not tuple or len(row) != 5
                       or any(type(v) is not bool for v in row) for row in self.visibility)):
            raise ValueError('invalid assessment or visibility')


def scene(seed, word, visit, slot, world, exam=False):
    """Couple conditions and policies by activity and its visit, never by chosen action."""
    if world not in WORLDS:
        raise ValueError('unknown distribution')
    rng = Random(f'gg2-{seed}-{word}-{visit}-{exam}')
    hot = Random(f'gg2-need-{seed}-{word}').randrange(2) ^ (rng.randrange(8) == 0)
    truth = tuple(rng.randrange(4) != 0 for _ in ACTIONS)
    high, low = rng.randrange(4, 6), rng.randrange(1, 4)
    if world in ('old', 'masked'):
        high, low = 3, 1
    sizes = (high, low) if not hot else (low, high)
    visibility = tuple(tuple(bool(rng.randrange(2)) for _ in range(5)) for _ in ACTIONS)
    if world in ('old', 'wide'):
        visibility = ((True,)*5,)*2
    when = fz.TIMES[(WORDS.index(word)//2) ^ exam]
    hint = when+' '+word if exam else word+' '+when
    return Case(ft.ANCHORS[slot % 2], ft.EXAM[slot] if exam else ft.TRAIN[slot//2],
                hint, hot, truth, sizes, visibility)


def apply(school, role, case, action, exam):
    anchor, item = case.anchor, case.item
    ft.observe(school, case.hint, anchor, item)
    ticket, price = ft.purchase(school, anchor, item, action, case.truth)
    standard = list(ft.uses(anchor, item, case.hot, case.truth, role, exam))
    cut = 1 if case.hot else 3
    uses, mask = [], []
    for group, n, visible in zip((standard[:cut], standard[cut:-1]), case.sizes, case.visibility, strict=True):
        uses.extend(group[i % len(group)] for i in range(n))
        mask.extend(visible[:n])
    uses.append(standard[-1])
    targets = [target for _, target in uses]
    outputs = [school.apply(text, ticket) for text, _ in uses]
    stats = ft.score(outputs, targets)
    ft.require(not stats['wrong'] and price == 2 and len(uses) == sum(case.sizes)+1,
               'invalid FT response or cost')
    visible = sum(flag and answer is not None
                  for flag, (answer, _) in zip(mask, outputs[:-1], strict=True))
    return stats['right'], visible


def question(seed, word, visit):
    return Random(f'gg2-ask-{seed}-{word}-{visit}').choice(ACTIONS)


def paid(school, seed, world, word, visit, slot):
    case = scene(seed, word, visit, slot, world)
    action = question(seed, word, visit)
    _, visible = apply(school, roles(seed)[case.anchor], case, action, False)
    return word, action, visible


def lessons(host, seed, world):
    school = ft.bind(host, ['gg2', seed, world])
    return tuple(paid(school, seed, world, w, i//4, i) for i, w in enumerate(WORDS*6))


def probes(seed, world):
    return [scene(seed, w, i//4, i, world, True) for i, w in enumerate(WORDS*2)]


def samples(copies, starts):
    for seed in starts:
        for world in WORLDS:
            host = copies[seed % 2]
            history = lessons(host, seed, world)
            school = ft.bind(host, ['gg2', seed, world])
            ask = Random(f'gg2-target-{seed}')
            for word, case in zip(WORDS*2, probes(seed, world), strict=True):
                action = ask.choice(ACTIONS)
                _, visible = apply(school, roles(seed)[case.anchor], case, action, True)
                for n in STEPS:
                    yield history[:n], (word, action, visible)


def job(weights):
    heads = [fz.fz.Receiver(fz.fz.rows(w)).head() for w in weights]
    return ([(h.decode(), fz.pin(h)) for h in heads], HINTS)


def prepare(history, model):
    cells = {w: gg.scores(model, history, w) for w in WORDS}
    return job([{w: c[k] for w, c in cells.items()} for k in ARMS])


def restart(jobs):
    plans, replay = fz.restart(jobs)
    alone, separate = fz.restart([([heads[-1]], hints) for heads, hints in jobs])
    ft.require(alone == [[plan[-1]] for plan in plans], 'cross-arm dependency')
    return plans, replay, separate


def evaluate(host, seed, world, plans):
    school = ft.bind(host, ['gg2', seed, world])
    cases = probes(seed, world)
    ft.require([c.hint for c in cases] == HINTS, 'changed test order')
    outputs = []
    # The immutable host repeats identical decisions identically. Share
    # their assessment only after every arm has irrevocably selected.
    assessments = {}
    for plan in plans:
        ft.require(len(plan) == 8 and plan[:4] == plan[4:], 'invalid materialized head')
        measurements = []
        for c, a in zip(cases, plan, strict=True):
            if (c, a) not in assessments:
                assessments[c, a] = apply(school, roles(seed)[c.anchor], c, a, True)
            measurements.append(assessments[c, a])
        actual, shown = zip(*measurements, strict=True)
        picked = sum(ACTIONS.index(a) << j for j, a in enumerate(plan[:4]))
        outputs.append((picked, actual, sum(shown)))
    return outputs


def totals(outputs, previous=None):
    rows = []
    for i, (chosen, hits, visible) in enumerate(outputs):
        gained = dropped = 0
        if previous is not None:
            before, prior, _ = previous[i]
            for j in range(8):
                if (before ^ chosen) & (1 << (j % 4)):
                    gained += hits[j]
                    dropped += prior[j]
            ft.require(sum(hits)-gained+dropped == sum(prior), 'inconsistent changes')
        rows.append([chosen, sum(hits), visible, gained, dropped])
    return rows


def summary(rows, arms, worlds, value=1):
    results = {}
    for world in worlds:
        group = [r[-1] for r in rows if r[1] == world]
        diffs = {}
        for j, arm in enumerate(arms[:-1]):
            d = [v[-1][value]-v[j][value] for v in group]
            diffs[arm] = [sum(d), sum(x > 0 for x in d), sum(x < 0 for x in d), min(d), max(d)]
        results[world] = dict(diffs=diffs, passed=all(d > 0 and w > l for d, w, l, _, _ in diffs.values()))
    return results


def run(starts=EXAM, calibration=CALIBRATION):
    starts = validate(starts, EXAM)
    calibration = validate(calibration, CALIBRATION)
    copies = hosts()
    before = [fz.protected(h) for h in copies]
    model = gg.fit(samples(copies, calibration))
    ft.require(before == [fz.protected(h) for h in copies], 'changed calibration host')
    copies = hosts()
    jobs = []
    for seed in starts:
        for world in WORLDS:
            history = lessons(copies[seed % 2], seed, world)
            jobs.extend(prepare(history[:n], model) for n in STEPS)
    plans, replay, separate = restart(jobs)
    rows = []
    for seed in starts:
        for world in WORLDS:
            row = [seed, world]
            previous = None
            combined = sum(plans[len(rows)*3:len(rows)*3+3], [])
            results = evaluate(copies[seed % 2], seed, world, combined)
            for i, n in enumerate(STEPS):
                outputs = results[i*len(ARMS):(i+1)*len(ARMS)]
                row.append(totals(outputs, previous))
                previous = outputs
            rows.append(row)
    ft.require(before == [fz.protected(h) for h in copies], 'changed FH answer')
    result = summary(rows, ARMS, WORLDS)
    return dict(schema='vw-gg2-1', model=model, arms=ARMS, steps=STEPS, replay=replay,
                isolated=separate, calibration_contacts=len(calibration)*4*64, exam_contacts=16,
                fields=['choices', 'right', 'visible', 'gained', 'dropped'], rows=rows,
                summary=result, passed=all(result[w]['passed'] for w in ('masked', 'both')))


if __name__ == '__main__':
    if sys.argv[1:]:
        raise SystemExit('usage: partial11gg2.py')
    print(encode(run()).decode())
