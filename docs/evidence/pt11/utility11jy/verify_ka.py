"""Regenerate the KA record from Banking77, without importing the experiment."""
import csv
from fractions import Fraction
from hashlib import sha256
import io
import json
from pathlib import Path
from random import Random
import re
import sys
import zlib

import numpy as np

FILES = {'categories.json': '53261da888122daf2d120d925458631d9619e15d82e56052e7a42e535ce32b63',
         'train.csv': 'b06e26ac675513959a63135f11b94ea7786ed02da65db93a5650d8838cbc664b',
         'test.csv': 'd12d6e3bc4c3103966ae786dc435913c0c563dfa328f5a3646d0e62cfeeb474d'}
FIELDS = ('hits won lost lesson row foreign checks rejected pairs probes cost16 net16 late '
          'final withdrawn').split()
ARMS = 'none lesson row nearest double value'.split()


def wire(value):
    return json.dumps(value, separators=(',', ':'), sort_keys=True).encode()


def read(root):
    files = {}
    for name, check in FILES.items():
        data = (root/name).read_bytes()
        if sha256(data).hexdigest() != check:
            raise ValueError('KA source mismatch')
        files[name] = data.decode()
    labels = json.loads(files['categories.json'])
    seen = set()
    for name in ('train.csv', 'test.csv'):
        groups = {k: [] for k in labels}
        for item in csv.DictReader(io.StringIO(files[name], newline='')):
            words = re.findall(r'[a-z0-9]+', item['text'].lower())
            if not words:
                continue
            row = np.zeros(2048, dtype=np.int64)
            for w in words:
                row[zlib.crc32(('w:'+w).encode()) & 2047] += 4
                padded = '^' + w + '$'
                for j in range(len(w)):
                    row[zlib.crc32(('c:'+padded[j:j+3]).encode()) & 2047] += 1
            q = np.rint((row*1024) / np.sqrt(row @ row)).astype(np.int64)
            key = q.astype('<i2').tobytes()
            if key not in seen:
                groups[item['category']].append(q)
                seen.add(key)
        yield list(groups.values())


def norm(x):
    return np.rint(x * (1024 / np.sqrt((x*x).sum(axis=-1, keepdims=True))))


def practice(local, donors, checks, labels, score):
    """Compare only with the best unchanged rival using an explicit tie key."""
    n = len(labels)
    taught = norm(local[labels] + checks)
    merged = donors[labels]
    alt = np.where(merged.any(axis=1)[:, None], norm(merged + taught), taught)
    new = (alt @ checks.T)*8 - labels[:, None]
    keys = score*8 - np.arange(7)
    order = np.argsort(keys, axis=1)
    best = order[:, -1]
    rival = np.where(best == labels[:, None], order[:, -2], best)
    better = new > keys[np.arange(n), rival]
    won = np.where(better, labels[:, None], rival) == labels
    np.fill_diagonal(won, False)
    return int(np.count_nonzero(won)) - int(np.count_nonzero(best == labels)) * (n-1)


def solve(group, fit, delay, lag, price, arm, stamp):
    base, offers, examples, requests, checks, tests, mask = group
    paid, imported = [], {}
    counts = dict.fromkeys(FIELDS, 0)
    truth = np.arange(14)//2
    initial = norm(base)

    def rebuild(t, withdraw=False):
        own = base.copy()
        for when in paid:
            if when + lag <= t:
                own[requests[when]] += examples[when]
        borrowed = np.zeros_like(own)
        if not withdraw:
            for slot, owner in imported.items():
                borrowed[slot] = offers[owner]
        directions = norm(own)
        both = norm(directions + borrowed)
        return own, borrowed, np.where(borrowed.any(axis=1)[:, None], both, directions)

    def answer(t, model, phase):
        panel = tests[t]
        actual = np.argmax(panel @ model.T, axis=1)
        packed = np.zeros((7, len(mask)), dtype='<i2')
        packed[:, mask] = model
        stamp.update(packed.tobytes())
        stamp.update(actual.astype('u1').tobytes())
        correct = actual == truth
        counts[phase] += int(np.count_nonzero(correct))
        if phase == 'hits':
            prior = panel @ initial.T
            before = np.argmax(prior, axis=1) == truth
            counts['won'] += int(np.count_nonzero(correct & ~before))
            counts['lost'] += int(np.count_nonzero(before & ~correct))

    for t in range(7):
        own, borrowed, current = rebuild(t)
        offered = t if fit == 'right' or (fit == 'mixed' and t % 2 == 0) else (t+1) % 7
        known = max(t-delay, 0)
        checked = delta = change = 0
        if arm == 'nearest':
            checked = 1
            action = 'row' if np.argmax(norm(own) @ offers[offered]) == t else 'lesson'
        elif arm in ('value', 'double'):
            action = 'lesson' if t + lag <= 6 else 'none'
            if known:
                n = 7 * known
                x = checks[:n]
                y = np.arange(n) % 7
                score = x @ current.T
                delta = practice(own, borrowed, x, y, score)
                counts['pairs'] += n*(n-1)
                fee = Fraction(price, 4)
                utility = {'none': 0, 'lesson': Fraction(delta*14*max(7-t-lag, 0), n*(n-1)) - fee}
                if arm == 'value' or known in [1, 2, 4]:
                    checked = 1
                    revised = current.copy()
                    revised[t] = norm(revised[t] + offers[offered])
                    new = np.argmax(x @ revised.T, axis=1)
                    change = int((new == y).sum() - (score.argmax(axis=1) == y).sum())
                    counts['probes'] += n
                    utility['row'] = Fraction(change*14*(7-t), n) - fee
                action = max(utility, key=utility.get)
        else:
            action = arm
        if action == 'lesson':
            paid.append(t)
        if action == 'row':
            imported[t] = offered
        counts['checks'] += checked
        counts['rejected'] += checked if action != 'row' else 0
        stamp.update(wire([action, checked, known, delta, change]))
        answer(t, rebuild(t)[2], 'hits')
    counts['lesson'] = len(paid)
    counts['row'] = len(imported)
    counts['foreign'] = sum(a != b for a, b in imported.items())
    counts['cost16'] = price * (counts['checks'] + 4*(len(paid) + len(imported)))
    counts['net16'] = 16*counts['hits'] - counts['cost16']
    counts['late'] = sum(t+lag > 6 for t in paid)
    answer(7, rebuild(9)[2], 'final')
    answer(7, rebuild(9, True)[2], 'withdrawn')
    return [counts[k] for k in FIELDS]


def prepare(seed, train, test):
    ids = Random('ka-order-%d' % seed).sample(list(range(77)), 77)
    draws = [Random('ka-draw-%d-%d' % (seed, i)).sample(list(range(len(g))), 25)
             for i, g in enumerate(train)]
    choices, groups = [], []
    for group in range(11):
        keys = ids[7*group:7*group+7]
        bank = np.array([[train[k][i] for i in draws[k]] for k in keys], dtype=float)
        # A training-only support projection preserves every integer score.
        mask = bank.any(axis=(0, 1))
        bank = bank[:, :, mask]
        tests = np.array([test[k][:16] for k in keys], dtype=float)[:, :, mask]
        panel = [tests[:, j:j+2].reshape(14, -1) for j in range(0, 16, 2)]
        base = bank[:, :3].sum(axis=1)
        donor = norm(bank[:, 3:11].sum(axis=1))
        lessons, selected = [], []
        for t in range(7):
            order = Random('ka-pool-%d-%d-%d' % (seed, 7*group, t)).sample(list(range(7)), 7)
            def gap(i):
                values = sorted(bank[i, t+11] @ norm(base).T)
                return values[-1] - values[-2]
            k = min(order, key=gap)
            selected.append(k)
            lessons.append(bank[k, t+11])
        choices.extend(selected)
        checks = np.vstack([bank[:, i] for i in range(18, 25)])
        groups.append((base, donor, lessons, selected, checks, panel, mask))
    return groups, sha256(wire([ids, draws, choices])).hexdigest()


def verify(path, root):
    raw = path.read_bytes()
    record = json.loads(raw)
    if raw != wire(record)+b'\n':
        raise ValueError('noncanonical KA record')
    expected = dict(schema='vw-price11ka-1', published=0, fields=FIELDS, files=FILES, schools=[])
    train, test = read(root)
    for seed in range(79000, 79008):
        groups, signature = prepare(seed, train, test)
        cases = []
        for fit in ['mixed', 'right', 'wrong']:
            for delay in [0, 3]:
                for lag in [0, 3]:
                    for price in [1, 4]:
                        runs = {}
                        for arm in ARMS:
                            h = sha256()
                            metrics = [solve(g, fit, delay, lag, price, arm, h) for g in groups]
                            runs[arm] = [list(map(sum, zip(*metrics, strict=True))), h.hexdigest()]
                        case = dict(fit=fit, delay=delay, lag=lag, price=price, runs=runs)
                        actual = record['schools'][seed-79000]['cases'][len(cases)]
                        if wire(actual) != wire(case):
                            raise ValueError(f'KA mismatch in school {seed}, case {len(cases)}')
                        cases.append(case)
        expected['schools'].append(dict(seed=seed, split=signature, cases=cases))
    if wire(expected)+b'\n' != raw:
        raise ValueError('KA inventory or input mismatch')


if __name__ == '__main__':
    if len(sys.argv) not in (2, 3):
        raise SystemExit('usage: verify_ka.py RECORD [BANKING_DIRECTORY]')
    verify(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) == 3 else Path.cwd())
    print('PT11KA OK: 8 schools, 12672 episodes, 88704 choices, 12672 withdrawals')
