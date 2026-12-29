"""Local FT calibration and comparison. Test starts never enter fitting."""
import json
from pathlib import Path
from random import Random
import subprocess
import sys
from tempfile import TemporaryDirectory

CHILD = __name__ == '__main__' and sys.argv[1:] == ['--apply']
if CHILD:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'src'))

from vibeweights import local11gd as gd
from vibeweights.assess11fa import encode, pin

if not CHILD:
    if __package__:
        from . import partial11fz as fz
    else:
        import partial11fz as fz
    ft = fz.ft

CALIBRATION = range(13025, 13153)
EXAM = range(13153, 13217)
WORLDS = ('stable', 'varying')
STEPS = (4, 12, 24)
HINTS = [t+' '+w for w, t in gd.PAIRS]


def setup():
    return [ft.restore(ft.snapshot(reverse)) for reverse in (False, True)]


def roles(seed):
    return dict(zip(ft.ANCHORS, ft.fh.TERMS[::-1] if seed % 2 else ft.fh.TERMS))


def schedule(seed):
    """Independently shuffle volume and time coverage among activities."""
    rng = Random(f'gd-history-{seed}')
    order = rng.sample(gd.WORDS, 4)
    prob = dict(zip(gd.WORDS, rng.sample((0, 1, 2, 4), 4)))
    common = {w: rng.randrange(2) for w in gd.WORDS}
    for counts in ((2, 1, 1, 0), (3, 3, 1, 1), (5, 4, 2, 1)):
        block = [w for w, n in zip(order, counts) for _ in range(n)]
        rng.shuffle(block)
        for word in block:
            yield word+' '+gd.TIMES[common[word] ^ (rng.randrange(8) < prob[word])]


def scenes(seed, world, probe):
    # Unknown activity preferences and coverage are independent of each other.
    preferences = Random(f'gd-needs-{seed}')
    hot = {w: preferences.randrange(2) for w in gd.WORDS}
    flip = {w: preferences.randrange(2) if world == 'varying' else 0 for w in gd.WORDS}
    draws = Random(f'gd-scenes-{seed}-{probe}')
    for i, hint in enumerate(HINTS if probe else schedule(seed)):
        word, time = gd.pair(hint)
        item = ft.EXAM[i] if probe else ft.TRAIN[i//2]
        action = hot[word] ^ (flip[word] if time == 'morgen' else 0) ^ (draws.randrange(8) == 0)
        truth = tuple(draws.randrange(4) != 0 for _ in gd.ACTIONS)
        yield ft.ANCHORS[i % 2], item, hint, action, truth


def paid(host, seed, world, probe=False):
    school = ft.bind(host, [seed, world, 'gd'])
    role = roles(seed)
    rng = Random(f'gd-paid-{seed}-{probe}')
    lessons = []
    for case in scenes(seed, world, probe):
        action = rng.choice(gd.ACTIONS)
        reward, _, _, cost = fz.apply_one(school, case, role[case[0]], action, probe)
        ft.require(cost == 2, 'missing contacts')
        lessons.append((case[2], action, reward))
    ft.require(len(lessons) == (8 if probe else 24), 'incomplete instruction')
    return tuple(lessons)


def calibration(hosts, starts):
    for seed in starts:
        for world in WORLDS:
            host = hosts[seed % 2]
            history = paid(host, seed, world)
            targets = paid(host, seed, world, True)
            for n in STEPS:
                for target in targets:
                    yield history[:n], target


def validated(starts, allowed):
    values = tuple(starts)
    if (not values or any(type(i) is not int or i not in allowed for i in values)
            or len(values) != len(set(values))):
        raise ValueError('expected distinct integer starts from the specified partition')
    return values


def train(starts=CALIBRATION):
    starts = validated(starts, CALIBRATION)
    hosts = setup()
    before = [fz.protected(h) for h in hosts]
    model = gd.fit(calibration(hosts, starts))
    ft.require(before == [fz.protected(h) for h in hosts], 'changed calibration host')
    return model


def prepare(lessons, model):
    predictions = [gd.forecast(lessons, hint, model) for hint in HINTS]
    heads = []
    for arm in gd.ARMS:
        cells = [[g[arm], p.get(arm, 0)] for g, p, _ in predictions]
        raw = encode(cells)
        heads.append((raw.decode(), pin(raw)))
    return (heads, HINTS), [n for _, _, n in predictions]


def replay(jobs):
    return [[gd.predict(data.encode(), digest, hints) for data, digest in heads]
            for heads, hints in jobs]


def restart(jobs):
    cmd = [sys.executable, '-I', '-B', '-W', 'error', str(Path(__file__).resolve()), '--apply']
    with TemporaryDirectory() as root:
        raw = subprocess.check_output(cmd, cwd=root, input=encode(jobs), timeout=60)
    ft.require(raw == encode(replay(jobs)), 'restart mismatch')
    return json.loads(raw), pin(raw)


def evaluate(host, seed, world, plans):
    role = roles(seed)
    school = ft.bind(host, [seed, world, 'gd'])
    cases = list(scenes(seed, world, True))
    ft.require([c[2] for c in cases] == HINTS, 'changed test order')
    outputs = []
    for plan in plans:
        results = [fz.apply_one(school, c, role[c[0]], gd.ACTIONS[action], True)
                   for c, (action, _) in zip(cases, plan, strict=True)]
        hits, lost, silent, cost = map(sum, zip(*results, strict=True))
        ft.require(cost == 16 and hits+lost+silent == 40, 'incomplete exam')
        outputs.append([hits, lost, silent, cost, [r[0] for r in results]])
    return outputs


def row(seed, world, n, support, plans, outputs, previous):
    # Actions cover disjoint uses. A changed action loses every earlier hit
    # on that item, even if it immediately gains the same number elsewhere.
    scores = []
    for j, (plan, result) in enumerate(zip(plans, outputs, strict=True)):
        gained = dropped = 0
        if previous is not None:
            last_plan, last_result = previous
            for i, (action, _) in enumerate(plan):
                if action != last_plan[j][i][0]:
                    gained += result[4][i]
                    dropped += last_result[j][4][i]
            ft.require(result[0]-gained+dropped == last_result[j][0], 'lost old uses')
        scores.append(result[:4]+[gained, dropped])
    # Same paid, informative probes for all three probability forecasts.
    errors = [0]*len(gd.WIDTH)
    valid = 0
    for i, reward in enumerate(outputs[-1][4]):
        if reward:
            valid += 1
            label = gd.UNIT*int((plans[-1][i][0] == 0) == (reward == 3))
            for j, plan in enumerate(plans[-len(errors):]):
                errors[j] += (label-plan[i][1])**2
    strata = []
    for group in (0, 1, 2):
        indexes = [i for i, (_, count) in enumerate(support) if min(2, count) == group]
        strata.append([len(indexes)]+[sum(r[4][i] for i in indexes) for r in outputs])
    return [seed, world, n, scores, valid, errors, strata]


def summary(rows):
    result = {}
    for world in WORLDS:
        group = [r for r in rows if r[1] == world and r[2] == STEPS[-1]]
        diffs = {}
        for j, arm in enumerate(gd.ARMS[:-1]):
            delta = [r[3][-1][0]-r[3][j][0] for r in group]
            diffs[arm] = [sum(delta), sum(x > 0 for x in delta), sum(x < 0 for x in delta)]
        errors = list(map(sum, zip(*(r[5] for r in group), strict=True)))
        passed = all(d > 0 and w > l for d, w, l in diffs.values()) and errors[-1] < errors[0]
        result[world] = dict(diffs=diffs, errors=errors, valid=sum(r[4] for r in group), passed=passed)
    return result


def run(starts=EXAM, calibration_starts=CALIBRATION):
    starts = validated(starts, EXAM)
    calibration_starts = validated(calibration_starts, CALIBRATION)
    model = train(calibration_starts)
    hosts = setup()
    before = [fz.protected(h) for h in hosts]
    jobs, labels = [], []
    for seed in starts:
        for world in WORLDS:
            history = paid(hosts[seed % 2], seed, world)
            for n in STEPS:
                job, support = prepare(history[:n], model)
                jobs.append(job)
                labels.append((seed, world, n, support))
    plans, digest = restart(jobs)
    isolated, separate = restart([([heads[-1]], hints) for heads, hints in jobs])
    ft.require(isolated == [[plan[-1]] for plan in plans], 'cross-arm dependency')
    rows = []
    previous = None
    for (seed, world, n, support), plan in zip(labels, plans, strict=True):
        if n == STEPS[0]:
            previous = None
        outputs = evaluate(hosts[seed % 2], seed, world, plan)
        rows.append(row(seed, world, n, support, plan, outputs, previous))
        previous = plan, outputs
    ft.require(before == [fz.protected(h) for h in hosts], 'changed FH answer')
    final = {arm: sum(r[3][j][0] for r in rows if r[2] == STEPS[-1]) for j, arm in enumerate(gd.ARMS)}
    report = summary(rows)
    return dict(schema='vw-gd-1', model=pin(encode(model)+b'\n'), arms=gd.ARMS,
                calibration_contacts=64*len(calibration_starts)*len(WORLDS),
                replay=digest, isolated=separate, rows=rows, final=final,
                fields=['right', 'lost', 'silent', 'contacts', 'gained', 'dropped'],
                summary=report, passed=all(v['passed'] for v in report.values()))


if __name__ == '__main__':
    if CHILD:
        sys.stdout.buffer.write(encode(replay(json.load(sys.stdin))))
    elif sys.argv[1:] == ['--model']:
        print(encode(train()).decode())
    elif not sys.argv[1:]:
        print(encode(run()).decode())
    else:
        raise SystemExit('usage: local11gd.py [--model]')
