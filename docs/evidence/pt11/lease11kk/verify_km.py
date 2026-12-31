"""Recompute PT11KM on an independently verified KL archive, without learner imports."""
from hashlib import sha256
from itertools import groupby, product
import json
from pathlib import Path
import sys


OFFERS = ('all', 'half', 'none', 'fall', 'rise')
RULES = ('quarter', 'half', 'kd')
ARMS = ('learned', 'doubling', 'always', 'local', 'fixed_1', 'fixed_2', 'fixed_4')


def wire(value):
    return json.dumps(value, separators=(',', ':'), sort_keys=True).encode('ascii') + b'\n'


def policy(arm, history, lag):
    """Emit a decision before looking at the newly available feedback.

    One revision per invocation. Close each failed phase to discard pending
    reports. history[i] has (size, own hits, potential repairs, potential harms).
    """
    if arm not in ARMS or lag not in (0, 2):
        raise ValueError('unknown KM arm or feedback clock')
    n = len(history)
    if arm in ('always', 'local'):
        yield from [arm]*n
        return
    if arm.startswith('fixed_'):
        duration = min(n, int(arm[-1]))
        yield from ['term']*duration + ['expired']*(n-duration)
        return

    # Deliver at the end of i + lag. First eligible decision is i + lag + 1.
    latency = lag + 1
    t = debt = failures = 0
    while t < n:
        trial = t
        yield 'initial_probe' if not t else ('timed_probe' if arm == 'doubling' else 'error_probe')
        t += 1
        while t < min(n, trial + latency):
            yield 'waiting'
            t += 1
        if t == n:
            return

        size, _, won, lost = history[trial]
        balance = 64*(won - lost) - size
        if balance > 0:
            debt = failures = 0
            start = t
            while t < n:
                yield 'positive'
                t += 1
                trial = t - latency
                if trial >= start:
                    size, _, won, lost = history[trial]
                    balance = balance//2 + 64*(won - lost) - size
                    if balance <= 0:
                        break
            if t == n:
                return

        failures += 1
        debt += max(1, lost - won)
        if arm == 'doubling':
            resume = trial + 2**failures
            while t < min(n, resume):
                yield 'retired'
                t += 1
        else:
            start = t
            errors = 0
            while t < n and errors <= debt:
                yield 'retired'
                t += 1
                if t - latency >= start:
                    size, hits = history[t - latency][:2]
                    errors += size - hits


def audit(arm, stream, lag):
    reasons = []
    seen = set()
    for version, items in groupby(stream, key=lambda x: x[0]):
        if version in seen:
            raise ValueError('KM reused a retired revision')
        seen.add(version)
        reasons.extend(policy(arm, [row for _, row in items], lag))

    totals = [0]*9
    for (_, (n, own, won, lost)), reason in zip(stream, reasons, strict=True):
        live = reason in ('always', 'term', 'positive')
        probe = reason.endswith('_probe')
        effect = (own + won - lost, won, lost, 0, 0) if live else (own, 0, 0, won, lost)
        costs = (n*(live or probe), n*probe, n*live)
        totals = [a + b for a, b in zip(totals, (n, *effect, *costs), strict=True)]
    return [totals, reasons + ['withdrawn']]


def compare(local, aided):
    if any(type(x) is not int or not 0 <= x < 8 for x in local + aided):
        raise ValueError('invalid KL prediction')
    target = [i//2 for i in range(16)]
    old = {i for i, (x, y) in enumerate(zip(local, target, strict=True)) if x == y}
    new = {i for i, (x, y) in enumerate(zip(aided, target, strict=True)) if x == y}
    return len(target), len(old), len(new - old), len(old - new)


def episode(stages, offer, rule, lag):
    stream = []
    for t in range(12):
        resolved = max(t - lag, 0)
        stage = stages[resolved]
        # KL stores the next batch first, followed by any later batches that
        # share this head on the slow clock. Only stage zero gets three.
        order = [0, 1, 2] if not resolved else [resolved, resolved + 2]
        start = 80 + 16*order.index(t)
        mode = {'fall': ('all', 'none'), 'rise': ('none', 'all')}.get(offer, (offer, offer))[t//6]
        case = stage['cases'][mode]
        a = stage['own'][1][start:start+16]
        b = case['scores'][rule][1][start:start+16]
        stream.append((case['revision'], compare(a, b)))
    arms = {arm: audit(arm, stream, lag) for arm in ARMS}
    return dict(offer=offer, rule=rule, delay=lag, arms=arms)


def expected(folder):
    raw = (Path(folder) / 'kl.json').read_bytes()
    source = json.loads(raw)
    if (wire(source) != raw or source['schema'] != 'vw-window-1'
            or type(source['published']) is not int or source['published'] != 0):
        raise ValueError('KM needs the canonical KL record')
    schools = []
    for school, (seed, side) in zip(source['schools'], product(range(28100, 28108), (0, 1)), strict=True):
        stages = school['stages']
        if (school['seed'], school['side']) != (seed, side) or len(stages) != 13:
            raise ValueError('KM incorrect KL school or stages')
        if len(stages[-1]['own'][1]) != 80:
            raise ValueError('KM missing local withdrawal batch')
        episodes = [episode(stages, offer, rule, lag)
                    for offer, rule, lag in product(OFFERS, RULES, (0, 2))]
        schools.append(dict(seed=seed, side=side, episodes=episodes))
    return dict(schema='vw-retire-1', published=0, kl=sha256(raw).hexdigest(), schools=schools)


def verify(raw, result):
    if raw != wire(result):
        raise ValueError('KM lineage, history, decision or accounting mismatch')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('usage: verify_km.py RECORD DIRECTORY')
    verify(Path(sys.argv[1]).read_bytes(), expected(sys.argv[2]))
    print('PT11KM OK: 16 schools/sides, 480 episodes, 3360 histories')
