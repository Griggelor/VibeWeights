"""Estimate future demand from *past* routing, including unanswered requests."""
from collections import Counter
from dataclasses import astuple
from hashlib import sha256
import json
from math import exp, fsum, lgamma, log

from .demand11eo import Need, Workshop
from .tensor11cn import parse_json


def _digest(raw):
    return sha256(raw).hexdigest()


def _encode(obj):
    return json.dumps(obj, sort_keys=True, separators=(',', ':')).encode()


def _extend(old, counts):
    return tuple(a+b for a, b in zip(old, counts, strict=True))


def _log_evidence(prior, counts):
    # Integrated probability of the observed sequence of topics. The
    # ordering factor for a histogram cancels across candidate histories.
    return (lgamma(sum(prior))-lgamma(sum(prior)+sum(counts)) +
            fsum(lgamma(a+b)-lgamma(a) for a, b in zip(prior, counts, strict=True)))


class Traffic:
    """Finite-session monitor. Only histograms, no text, cues or gold labels.

    Each candidate represents a different start of the current period.
    All candidates see the same delayed stream. The router and scope must
    remain stable. Recalibration after changing either needs a new session.
    """
    MODES = ('periods', 'latest', 'total', 'decay')

    def __init__(self, base, mode, *, restart=.1):
        if (type(base) is not Workshop or mode not in self.MODES or
                type(restart) is not float or not 0 < restart < 1):
            raise ValueError('invalid session')
        self._scope, self._router = base.council.school.scope, base.council.school.router
        self._mode, self._restart = mode, restart
        self._root = _digest(_encode([self._scope, astuple(self._router)]))
        self._prior = (1,)*len(self._router.labels)
        self._rows = []
        self._states = []

    def _check(self, branch, scope, epoch):
        if (type(branch) is not Workshop or type(epoch) is not int or epoch != len(self._rows)
                or scope != self._scope or scope != branch.council.school.scope
                or self._router != branch.council.school.router):
            raise ValueError('foreign or stale demand')

    def observe(self, branch, scope, epoch, contexts):
        self._check(branch, scope, epoch)
        if isinstance(contexts, (str, bytes)):
            raise ValueError('expected context sequence')
        router = self._router
        row = Counter(router.route(s)[0] for s in contexts)
        self._append(tuple(row[key] for key in router.labels))
        return row[None]

    def _append(self, counts):
        if (len(counts) != len(self._prior) or
                any(type(n) is not int or n < 0 for n in counts) or sum(counts) > 2**31):
            raise ValueError('invalid histogram')
        if any(counts):
            if self._mode == 'periods':
                states = [(self._prior, log(self._restart))]
                states.extend((c, lp+log(1-self._restart)) for c, lp in self._states)
                joint = [(_extend(c, counts), lp+_log_evidence(c, counts)) for c, lp in states]
                high = max(lp for _, lp in joint)
                norm = high+log(fsum(exp(lp-high) for _, lp in joint))
                self._states = [(c, lp-norm) for c, lp in joint]
            else:
                old = self._states[0][0] if self._states else self._prior
                discount = {'latest':0., 'total':1., 'decay':2.**(-1/3)}[self._mode]
                base = tuple(1+(v-1)*discount for v in old)
                self._states = [(_extend(base, counts), 0.)]
        self._rows.append(counts)

    def estimate(self):
        states = self._states or [(self._prior, 0.)]
        masses = [(c, exp(lp)/sum(c)) for c, lp in states]
        return {key: fsum(c[i]*p for c, p in masses)
                for i, key in enumerate(self._router.labels)}

    def select(self, branch, scope, epoch, needs):
        self._check(branch, scope, epoch)
        snapshot, scores = branch.pin, self.estimate()
        if (type(needs) is not tuple or not needs or any(
                type(n) is not Need or n.snapshot != snapshot or n.world not in scores or
                n.cue not in branch.council.school.cues or type(n.count) is not int or n.count <= 0
                for n in needs)):
            raise ValueError('invalid demand')
        return min(needs, key=lambda n: (-scores[n.world], -n.count, n.world, n.cue))

    def pack(self):
        return _encode(dict(schema='vw-et-1', reader=self._root, mode=self._mode,
                            restart=self._restart, counts=self._rows))

    @classmethod
    def unpack(cls, raw, expected, branch):
        if type(raw) is not bytes or _digest(raw) != expected:
            raise ValueError('misbound traffic')
        doc = parse_json(raw)
        if type(doc.get('counts')) is not list:
            raise ValueError('missing rows')
        result = cls(branch, doc.get('mode'), restart=doc.get('restart'))
        if doc.get('reader') != result._root or doc.get('schema') != 'vw-et-1':
            raise ValueError('changed router or scope')
        for row in doc['counts']:
            if type(row) is not list:
                raise ValueError('malformed row')
            result._append(tuple(row))
        if raw != result.pack():
            raise ValueError('noncanonical traffic')
        return result
