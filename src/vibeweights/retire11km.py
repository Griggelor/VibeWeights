"""PT11KM. Online, one gate per recipient, donor and experimental arm.

The caller supplies canonical content IDs and controls delivery time. Only
feedback on previously sealed predictions may influence the next decision.
Full-information scoring is separate and has no access to the gate.
"""
from dataclasses import dataclass

import numpy as np


_TERMS = {'fixed_1': 1, 'fixed_2': 2, 'fixed_4': 4}
ARMS = ('learned', 'always', 'local', *_TERMS, 'doubling')


def _number(value, minimum=0):
    if type(value) is not int or value < minimum:
        raise ValueError('invalid KM count or step')


def _labels(raw, classes, n=None):
    if type(raw) is np.ndarray:
        if raw.ndim != 1 or raw.dtype.kind not in 'iu':
            raise ValueError('expected one integer vector')
    elif type(raw) not in (list, tuple):
        raise ValueError('expected a sequence of predictions or labels')
    if not len(raw) or (n is not None and len(raw) != n):
        raise ValueError('empty or inconsistent KM batch')
    values = []
    for x in raw:
        if type(x) is not int and not (isinstance(x, np.integer) and x.dtype.kind in 'iu'):
            raise ValueError('non-integer KM class')
        if not 0 <= int(x) < classes:
            raise ValueError('KM class out of range')
        values.append(int(x))
    return tuple(values)


@dataclass(frozen=True, slots=True)
class Decision:
    step: int
    revision: str | None
    classes: int
    use: bool
    check: bool
    reason: str


def _pair(local, aided, truth):
    own = sum(a == t for a, t in zip(local, truth, strict=True))
    won = lost = 0
    if aided is not None:
        for a, b, t in zip(local, aided, truth, strict=True):
            won += a != t and b == t
            lost += a == t and b != t
    return own, won, lost


def score(d, local, aided, truth):
    """External audit only. Requires *both* forecasts even on a skipped check.

    After withdrawal there is no counterfactual donor. Pass aided=None.
    Checks include live uses, probes are the remaining silent evaluations.
    """
    if (type(d) is not Decision or type(d.use) is not bool or type(d.check) is not bool
            or (d.use and not d.check) or (d.revision is None and d.check)
            or (d.revision is None) != (aided is None)):
        raise ValueError('inconsistent KM audit')
    _number(d.classes, 2)
    a = _labels(local, d.classes)
    n = len(a)
    b = None if aided is None else _labels(aided, d.classes, n)
    own, won, lost = _pair(a, b, _labels(truth, d.classes, n))
    return dict(n=n, correct=own + (won - lost if d.use else 0),
                repairs=won if d.use else 0, harms=lost if d.use else 0,
                missed=0 if d.use else won, avoided=0 if d.use else lost,
                checks=n * d.check, probes=n * (d.check and not d.use), uses=n * d.use)


class Gate:
    """Sequential laboratory protocol. decide -> record -> eventual feedback.

    Unanswered batches retain their lengths for matching. Only batches that
    can still influence the current phase retain their prediction snapshots.
    """

    def __init__(self, arm, classes):
        if type(arm) is not str or arm not in ARMS:
            raise ValueError('unknown KM arm')
        _number(classes, 2)
        self._arm, self._classes = arm, classes
        self._next, self._open = 0, None
        self._seen, self._revision = set(), None
        self._lengths, self._samples, self._ready = {}, {}, {}

    def _phase(self, mode):
        # No late result may reopen a retired phase, even on the same revision.
        self._mode = mode
        self._samples.clear()
        self._errors = 0

    def _advance(self):
        # In a delivery group, process by lesson age, never by callback order.
        # An older verdict arriving after a newer one was acted upon is stale.
        for step in sorted(self._ready):
            if step <= self._last:
                continue
            n, own, won, lost = self._ready[step]
            if self._mode == 'off':
                self._errors += n - own
                continue
            self._last = step
            self._gain = self._gain // 2 + 64 * (won - lost) - n
            if self._gain <= 0:
                self._gain = 0
                self._debt += max(1, lost - won)
                self._gap *= 2
                self._phase('off')
                break
            if self._mode == 'waiting':
                self._gap, self._debt = 1, 0
                self._phase('on')
                break
        self._ready.clear()

    def _policy(self, step):
        if self._arm in ('always', 'local'):
            return self._arm == 'always', self._arm == 'always', self._arm
        if self._arm in _TERMS:
            active = step - self._start < _TERMS[self._arm]
            return active, active, 'term' if active else 'expired'

        self._advance()
        if self._mode == 'on':
            return True, True, 'positive'
        if self._mode == 'waiting':
            return False, False, 'waiting'
        if self._mode == 'new':
            reason = 'initial_probe'
        elif self._arm == 'learned' and self._errors > self._debt:
            reason = 'error_probe'
        elif self._arm == 'doubling' and step - self._last >= self._gap:
            reason = 'timed_probe'
        else:
            return False, False, 'retired'
        self._phase('waiting')
        return False, True, reason

    def decide(self, step, revision):
        """Commit before the caller can submit this step's forecasts or labels."""
        _number(step)
        if self._open is not None or step != self._next:
            raise ValueError('unsealed predictions or nonconsecutive KM step')
        if revision is not None and (type(revision) is not str or not revision
                                     or revision != revision.strip()):
            raise ValueError('invalid KM content identity')
        if revision != self._revision:
            if revision in self._seen:
                raise ValueError('cannot reissue retired KM content')
            if revision is not None:
                self._seen.add(revision)
            self._revision, self._start = revision, step
            self._gain, self._debt, self._gap, self._last = 0, 0, 1, -1
            self._ready.clear()
            self._phase('new')
        action = (False, False, 'withdrawn') if revision is None else self._policy(step)
        self._open = Decision(step, revision, self._classes, *action)
        self._next += 1
        return self._open

    def record(self, step, local, aided=None):
        """Seal a complete batch. A skipped check may not supply donor forecasts."""
        _number(step)
        d = self._open
        if d is None or d.step != step or d.check != (aided is not None):
            raise ValueError('unmatched KM action or unbilled inspection')
        a = _labels(local, self._classes)
        b = _labels(aided, self._classes, len(a)) if d.check else None
        self._lengths[step] = len(a)
        if (d.revision is not None and self._arm in ('learned', 'doubling')
                and (d.check or (self._mode == 'off' and self._arm == 'learned'))):
            self._samples[step] = a, b
        self._open = None

    def feedback(self, step, truth):
        """Deliver once, also for late or withdrawn steps. Never rewrite a decision."""
        _number(step)
        if step not in self._lengths:
            raise ValueError('unrecorded or duplicate KM feedback')
        n = self._lengths[step]
        labels = _labels(truth, self._classes, n)
        if step in self._samples:
            a, b = self._samples.pop(step)
            self._ready[step] = n, *_pair(a, b, labels)
        del self._lengths[step]
