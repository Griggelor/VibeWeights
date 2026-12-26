"""Simulated teacher and independent local receipts for BI2/BJ2."""
from collections import Counter
import json
import subprocess
import sys
import tempfile
import time

from study11bc import parent, OUT, ROOT
from vibeweights.assistant11bi import Local, MODES, Profile
from vibeweights.questions11bc import read_policy

BANDS = (22, 29, 36, 43, 50, 57, 64, 71)
MARK = 'PRIVATE-TEST-'
CYCLE = (0, 1, 3, 2, 0, 1, 4, 5, 6, 7, 3, 4)


def receipt(index, proposed):
    def free(basket):
        return basket >= BANDS[index]
    return not free(proposed - 1) and free(proposed)


class Fixed:
    def __init__(self, fail=None):
        self.fail, self.log = fail, []

    def __call__(self, query):
        if query['op'] == 'threshold':
            if set(query) != {'op', 'tariff'}:
                raise ValueError('Unapproved metadata')
        elif set(query) != {'op', 'tariff', 'fee', 'basket'} or query['op'] != 'quote':
            raise ValueError('Unapproved delegation')
        if any(type(n) is not int for k, n in query.items() if k != 'op'):
            raise ValueError('Non-public type')
        self.log.append(json.dumps(query, sort_keys=True))
        if self.fail == 'blocked':
            raise PermissionError
        if self.fail == 'timeout':
            raise TimeoutError
        threshold = 22 + 7 * query['tariff']
        if self.fail == 'false':
            threshold += 2
        if query['op'] == 'threshold':
            return threshold
        return query['fee'] if query['basket'] < threshold else 0


def parameters():
    _, bb, sha = parent()
    return bb['reader'], read_policy(OUT / 'policy.json', sha)


def measure(mode, params, static=False):
    started = time.process_time()
    pupil = Local(mode, *params)
    users = [MARK + 'A', MARK + 'B']
    pupil.profiles = {users[0]: Profile('json'), users[1]: Profile('plain')}
    station = Fixed()
    counter = Counter(dict(correct=0, wrong=0, open=0, value_errors=0, format_errors=0))
    paths = Counter()
    for i, index in enumerate(CYCLE):
        if i == 6:
            pupil = Local.restore(pupil.snapshot(), *params)
            if not static:
                pupil.profiles[users[0]].change('plain')
            if pupil.profiles[users[1]].revision != 0:
                raise AssertionError('Cross-profile change')
        for person, key in enumerate(users):
            basket, fee = BANDS[index] + (i + person) % 2 - 1, 4
            output = pupil.solve(key, index, basket, fee, station, receipt, public_fixture=True)
            if output is None:
                counter['open'] += 1
                continue
            paths[output['origin']] += 1
            expected = 0 if basket >= BANDS[index] else fee
            value_ok = output['value'] == expected
            rendered = ('{"answer": %d}' % expected) if person == 0 and i < 6 else str(expected)
            style_ok = output['rendered'] == rendered
            counter['value_errors'] += int(not value_ok)
            counter['format_errors'] += int(value_ok and not style_ok)
            counter['correct' if value_ok and style_ok else 'wrong'] += 1
    state_bytes = len(pupil.snapshot().encode())
    del pupil.profiles[users[0]]
    restored = Local.restore(pupil.snapshot(), *params)
    if users[0] in restored.profiles or restored.profiles[users[1]] != Profile('plain'):
        raise AssertionError('Revocation')
    if MARK in ''.join(station.log):
        raise AssertionError('Leak')
    return dict(**counter, calls=len(station.log), request_bytes=sum(len(t.encode()) for t in station.log),
                origins=dict(paths), state_bytes=state_bytes, revoked=True,
                cpu_s=round(time.process_time()-started, 6)), restored.tuition.coeff


def offline(coeff):
    # Reuse only the real prediction class with empty memory, no fixture or solver scripts.
    code = """import json,sys
sys.path.insert(0,sys.argv[1])
from vibeweights.assistant11bi import Tuition
x = Tuition(tuple(json.load(sys.stdin)))
print(json.dumps([x.predict(k) for k in range(2,8)]))
"""
    with tempfile.TemporaryDirectory() as td:
        p = subprocess.run([sys.executable, '-I', '-S', '-B', '-c', code, str(ROOT / 'src')],
                           input=json.dumps(coeff), cwd=td, text=True, capture_output=True,
                           timeout=15, check=True)
    return json.loads(p.stdout)


def run():
    start = time.process_time()
    params = parameters()
    rows = {}
    for mode in MODES:
        rows[mode], coeff = measure(mode, params)
        if mode == 'weights':
            predicted, original = offline(coeff), offline(())
    rows['static'], _ = measure('weights', params, True)
    failed = {}
    for fail in ('false', 'blocked', 'timeout'):
        user = Local('weights', *params)
        user.profiles[MARK] = Profile('plain')
        teacher = Fixed(fail)
        before = user.snapshot()
        answer = user.solve(MARK, 1, 30, 4, teacher, receipt)
        if answer is not None or before != user.snapshot() or len(teacher.log) != 1:
            raise AssertionError(fail)
        failed[fail] = 'open'
    # With a nonlinear exception in level 6 a straight line alone cannot be trusted.
    non_linear = list(BANDS[2:])
    non_linear[4] += 5
    cpu = time.process_time() - start
    if cpu > 30 or any(row['calls'] > 24 for row in rows.values()):
        raise RuntimeError('Budget')
    result = dict(arms=rows, teacher='local-linear-1', profiles=2, tasks=24,
                  errors=failed, offline_before=sum(v is not None for v in original),
                  offline_exact=sum(a == b for a, b in zip(predicted, BANDS[2:], strict=True)),
                  nonlinear_errors=sum(a != b for a, b in zip(predicted, non_linear, strict=True)),
                  cpu_s=round(cpu, 6))
    if MARK in json.dumps(result):
        raise RuntimeError('Public log')
    return result


if __name__ == '__main__':
    print(json.dumps(run(), allow_nan=False))
