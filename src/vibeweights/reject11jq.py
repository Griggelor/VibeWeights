"""Small open-set intent classifier. The only fitted inputs are aggregate rows."""
from hashlib import sha256

import numpy as np

D = 2048
Q = 10**6
LIMIT = 2**63-1
ARMS = ('accept', 'reject', 'peak', 'gap', 'sum', 'two', 'six')


def check_rows(rows, n):
    if (type(rows) is not np.ndarray or rows.shape != (n, D) or rows.dtype.kind not in 'iu'
            or n == 0 or rows.min() < 0 or rows.max() > 1024 or not rows.any(axis=1).all()):
        raise ValueError('invalid request vectors')


def prototype(groups, n, centered):
    if len(groups) != 150 or type(n) is not int or n not in (8, 64) or type(centered) is not bool:
        raise ValueError('invalid school')
    for block in groups:
        check_rows(block[:n], n)
    bank = np.stack([block[:n].sum(0, dtype=np.int64) for block in groups])
    return 150*bank-bank.sum(0) if centered else bank


def validate(bank):
    if (type(bank) is not np.ndarray or bank.shape != (150, D) or bank.dtype.kind != 'i'
            or bank.min() < -10**7 or bank.max() > 10**7 or not bank.any(axis=1).all()):
        raise ValueError('invalid class bank')


def describe(bank, x):
    validate(bank)
    check_rows(x, len(x))
    rows, data = bank.astype(float), x.astype(float)
    norm = np.linalg.norm(rows, axis=1)[None, :]*np.linalg.norm(data, axis=1)[:, None]
    scores = np.rint(Q*(data @ rows.T)/norm).astype(np.int64)
    top = scores.argmax(1)
    first, second, third = np.sort(scores, axis=1)[:, -1:-4:-1].T
    groups = scores.reshape(len(x), 10, 15).max(2)
    outside = np.where(np.arange(10) == (top//15)[:, None], -Q-1, groups).max(1)
    mean = scores.sum(1)//150
    spread = np.abs(scores-mean[:, None]).sum(1)//150
    return top, np.column_stack([first, first-second, first-third, first-outside, mean, spread])


def regression(features, top, labels, size):
    if (size not in (2, 6) or features.shape != (len(top), 6) or labels.shape != top.shape
            or labels.dtype.kind != 'i' or labels.min() != -1 or not 0 <= labels.max() < 150
            or top.min() < 0 or top.max() >= 150):
        raise ValueError('invalid supervision')
    known = labels >= 0
    mass = np.where(known, .5/known.sum(), .5/(~known).sum())
    x = features[:, :size].astype(float)/Q
    y = np.where(top == labels, 1., -1.)
    mean = mass @ x
    scale = np.sqrt(mass @ ((x-mean)**2))
    scale[np.ptp(x, axis=0) == 0] = 1.
    z = (x-mean)/scale
    center = mass @ y
    w = np.linalg.solve((z.T*mass)@z + .01*np.eye(size), (z.T*mass)@(y-center))/scale
    coefficients = np.zeros(7)
    coefficients[:size], coefficients[6] = w, center-mean@w
    if not np.isfinite(coefficients).all() or abs(coefficients).max() > 10**5:
        raise ArithmeticError('unstable coefficients')
    return np.rint(Q*coefficients).astype(np.int64)


def fit(features, top, labels):
    rules = np.zeros((len(ARMS), 7), dtype=np.int64)
    rules[2, 0] = rules[3, 1] = Q
    rules[4] = rules[2]+rules[3]
    for i, size in enumerate((2, 6), 5):
        rules[i] = regression(features, top, labels, size)
    return rules


def levels(features, rules):
    if (rules.shape != (len(ARMS), 7) or rules.dtype.kind != 'i'
            or int(rules.min()) < -10**11 or int(rules.max()) > 10**11
            or features.dtype.kind != 'i' or features.ndim != 2 or features.shape[1] != 6
            or not len(features) or features.min() < -2*Q or features.max() > 2*Q):
        raise ValueError('unsafe gate')
    return features.astype(np.int64) @ rules[:, :6].T + Q*rules[:, 6].astype(np.int64)


def cutoff(scores, top, labels):
    known = labels >= 0
    n, m = int(known.sum()), int((~known).sum())
    if (not n or not m or scores.shape != labels.shape or top.shape != labels.shape
            or scores.dtype.kind != 'i' or labels.dtype.kind != 'i' or labels.min() < -1
            or labels.max() >= 150 or top.min() < 0 or top.max() >= 150
            or scores.max() >= LIMIT or scores.min() <= -LIMIT):
        raise ValueError('invalid calibration')
    order = np.argsort(scores)[::-1]
    values = scores[order]
    ends = np.flatnonzero(np.r_[values[:-1] != values[1:], True])
    good = (top == labels)[order].cumsum()[ends]
    bad = (~known)[order].cumsum()[ends]
    net = good*m-bad*n
    # Ties retain the shortest accepted prefix, with the fewest outsiders.
    if net.max() <= 0:
        return LIMIT
    return int(values[ends[net.argmax()]])


def calibrate(values, top, labels):
    return np.array([-LIMIT, LIMIT] + [cutoff(v, top, labels) for v in values.T[2:]], dtype=np.int64)


def pack(bank, rules, cuts):
    validate(bank)
    levels(np.zeros((1, 6), int), rules)
    if (cuts.dtype.kind != 'i' or cuts.shape != (7,) or cuts[:2].tolist() != [-LIMIT, LIMIT]
            or cuts.min() < -LIMIT):
        raise ValueError('invalid thresholds')
    body = b'JQ01' + bank.astype('<i4').tobytes() + rules.astype('<i8').tobytes() + cuts.astype('<i8').tobytes()
    return body + sha256(body).digest()


def infer(packet, queries):
    end = 4+4*150*D
    if (type(packet) is not bytes or len(packet) != end+8*56+32 or packet[:4] != b'JQ01'
            or sha256(packet[:-32]).digest() != packet[-32:]):
        raise ValueError('invalid gate packet')
    bank = np.frombuffer(packet[4:end], '<i4').reshape(150, D)
    rules = np.frombuffer(packet[end:-88], '<i8').reshape(7, 7)
    cuts = np.frombuffer(packet[-88:-32], '<i8')
    if pack(bank, rules, cuts) != packet:
        raise ValueError('invalid layout')
    top, features = describe(bank, queries)
    return top, levels(features, rules) >= cuts
