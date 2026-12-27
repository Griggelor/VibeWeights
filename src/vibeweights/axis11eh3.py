"""Compile a frozen binary context axis and retain only scores for unseen words."""
from dataclasses import dataclass
from hashlib import sha256
import json
import numpy as np

from .tensor11cn import parse_json
from .world11eh import Router, tokens


def normalized(x):
    norm = np.linalg.norm(x, axis=-1, keepdims=True)
    if not np.isfinite(norm).all() or np.any(norm <= 1e-12):
        raise ValueError('degenerate vector or axis')
    return x/norm


def fingerprint(router):
    if type(router) is not Router or len(router.labels) != 2 or router.withheld is not None:
        raise ValueError('binary router required')
    return sha256(json.dumps((router.labels, router.weights), separators=(',', ':')).encode()).hexdigest()


@dataclass(frozen=True, slots=True)
class Axis:
    router: Router
    scores: tuple

    def __post_init__(self):
        fingerprint(self.router)
        if type(self.scores) is not tuple or len(self.scores) > 65536:
            raise ValueError('invalid axis')
        previous = ''
        learned = {w for w, _, _ in self.router.weights}
        for row in self.scores:
            if (type(row) is not tuple or len(row) != 2
                    or len(tokens(row[0])) != 1 or row[0] <= previous or row[0] in learned
                    or type(row[1]) is not int or abs(row[1]) > 1000):
                raise ValueError('invalid projected token')
            previous = row[0]

    @classmethod
    def fit(cls, lessons, words, matrix):
        lessons = tuple(lessons)
        router = Router.fit(lessons)
        fingerprint(router)
        seen = set().union(*(tokens(t) for t, _ in lessons))
        x = np.asarray(matrix)
        if (type(words) is not tuple or not all(len(tokens(w)) == 1 for w in words)
                or tuple(sorted(set(words))) != words or not seen.issubset(words)
                or x.ndim != 2 or x.shape[0] != len(words) or not x.shape[1]
                or x.dtype.kind not in 'iuf' or not np.isfinite(x).all()):
            raise ValueError('invalid vector inventory')
        index = {w: i for i, w in enumerate(words)}
        x = x.astype(np.float64, copy=False)
        x = normalized(x-x[[index[w] for w in sorted(seen)]].mean(axis=0))
        centers = []
        for label in router.labels:
            rows = [index[w] for w, group, n in router.weights if label == group and n >= 2]
            if not rows:
                raise ValueError('missing anchors')
            centers.append(x[rows].mean(axis=0))
        z = np.rint(1000*(x @ normalized(centers[0]-centers[1])))
        return cls(router, tuple((w, int(z[i])) for w, i in index.items() if w not in seen))

    def route(self, text, propose=120, veto=60):
        if (type(propose) is not int or type(veto) is not int
                or not 1 <= veto <= propose <= 1001):
            raise ValueError('inconsistent thresholds')
        known, path = self.router.route(text)
        if path not in ('unknown', 'selected'):
            return None, path
        bag = tokens(text)
        strong = {known} if known else set()
        weak = set()
        for w, score in self.scores:
            if w not in bag or abs(score) < veto:
                continue
            label = self.router.labels[int(score < 0)]
            weak.add(label)
            if abs(score) >= propose:
                strong.add(label)
        if len(weak | strong) > 1:
            return None, 'conflict'
        if not strong:
            return None, 'unknown'
        return next(iter(strong)), 'selected' if known else 'projected'

    def pack(self):
        return json.dumps(dict(schema='vw-axis-1', router=fingerprint(self.router),
                               scores=self.scores), sort_keys=True, separators=(',', ':')).encode()

    @classmethod
    def unpack(cls, router, raw, pin):
        if (type(raw) is not bytes or len(raw) > (6 << 20) or type(pin) is not str
                or sha256(raw).hexdigest() != pin):
            raise ValueError('unverified axis')
        rows = parse_json(raw).get('scores')
        if type(rows) is not list or not all(type(r) is list for r in rows):
            raise ValueError('invalid scores')
        axis = cls(router, tuple(map(tuple, rows)))
        if raw != axis.pack():
            raise ValueError('router mismatch or noncanonical axis')
        return axis
