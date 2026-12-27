"""Credit for selected EO questions, learned from later verified outcomes only."""
from dataclasses import dataclass
from hashlib import sha256
import json
from math import sqrt
import re

from .corroborate11dn import _name
from .demand11eo import Need
from .tensor11cn import parse_json


def _natural(value):
    return type(value) is int and 0 <= value < 2**63


def _pin(value):
    return type(value) is str and re.fullmatch('[a-f0-9]{64}', value)


@dataclass(frozen=True, slots=True)
class Trial:
    """One historical decision. Its identifier stays fixed across reviews."""
    scope: str
    epoch: int
    before: str
    after: str
    world: str
    cue: str

    def __post_init__(self):
        if (not _natural(self.epoch) or not _pin(self.before) or not _pin(self.after)
                or self.before == self.after or not all(_name(s) for s in
                                                       (self.scope, self.world, self.cue))):
            raise ValueError('invalid trial')

    @property
    def key(self):
        return sha256(json.dumps(self.row(), separators=(',', ':')).encode()).hexdigest()

    def row(self):
        return [self.scope, self.epoch, self.before, self.after, self.world, self.cue]


@dataclass(frozen=True, slots=True)
class Review:
    """Whole-window replacement. No review and a reviewed zero are distinct."""
    key: str
    revision: int
    arrived: int
    right: int
    wrong: int

    def __post_init__(self):
        if (not _pin(self.key) or not all(_natural(v) for v in
                (self.revision, self.arrived, self.right, self.wrong)) or self.revision == 0):
            raise ValueError('invalid review')

    def row(self):
        return [self.key, self.revision, self.arrived, self.right, self.wrong]


class Credit:
    """A local, revision-aware selector. Host owns trusted review delivery.

    Question identity includes the EO transition. Older revisions cannot
    reappear. The learned score has no access to the teacher or exam items.
    """
    def __init__(self, scope, *, half_life=3):
        if half_life is not None and (not _natural(half_life) or not half_life):
            raise ValueError('invalid half life')
        self._scope = _name(scope)
        self._half_life = half_life
        self._epochs = {}
        self._reviews = {}
        self._seen = set()
        self._tip = None
        self._clock = 0

    def register(self, trial):
        if type(trial) is not Trial or trial.scope != self._scope or trial.epoch < self._clock:
            raise ValueError('wrong scope or stale trial')
        # A question cannot earn twice through two continuations of one snapshot.
        if ((self._tip is not None and trial.before != self._tip)
                or trial.after in self._seen):
            raise ValueError('duplicate choice')
        self._epochs[trial.key] = trial
        self._seen.update((trial.before, trial.after))
        self._tip = trial.after
        self._clock = trial.epoch

    def review(self, feedback):
        if type(feedback) is not Review or feedback.key not in self._epochs:
            raise ValueError('unregistered observation')
        previous = self._reviews.get(feedback.key)
        if previous == feedback:
            return False
        if ((previous and feedback.revision <= previous.revision)
                or feedback.arrived < self._clock
                or feedback.arrived <= self._epochs[feedback.key].epoch):
            raise ValueError('premature, stale or conflicting review')
        self._reviews[feedback.key] = feedback
        self._clock = feedback.arrived
        return True

    def estimates(self, epoch):
        if not _natural(epoch) or epoch < self._clock:
            raise ValueError('cannot query past state')
        weights = {}
        for key, trial in self._epochs.items():
            r = self._reviews.get(key)
            if r is None:
                continue
            age = epoch - trial.epoch - 1
            w = 1. if self._half_life is None else 2.**(-age/self._half_life)
            signal, mass = weights.get(trial.world, (0., 0.))
            weights[trial.world] = signal+w*(r.right-4*r.wrong), mass+w
        return weights

    def _inputs(self, needs, snapshot, scope):
        if (scope != self._scope or not _pin(snapshot) or type(needs) is not tuple
                or self._tip is not None and self._tip != snapshot
                or not needs or any(type(n) is not Need or n.snapshot != snapshot
                or not _natural(n.count) or not n.count or not _name(n.world)
                or not _name(n.cue) for n in needs)):
            raise ValueError('incompatible needs')

    def forecast(self, epoch):
        weights = self.estimates(epoch)
        prior = sum(t for t, _ in weights.values()) / max(1., sum(m for _, m in weights.values()))

        def predict(world):
            total, mass = weights.get(world, (0., 0.))
            expected = (total+prior)/(1+mass)
            exploration = (1+abs(prior))/sqrt(1+mass)
            return expected, expected+exploration
        return predict

    def select(self, needs, epoch, *, snapshot, scope):
        self._inputs(needs, snapshot, scope)
        predict = self.forecast(epoch)
        return min(needs, key=lambda n: (-predict(n.world)[1], -n.count, n.world, n.cue))

    def pack(self):
        data = dict(schema='vw-ep-1', scope=self._scope, half_life=self._half_life,
                    trials=[t.row() for t in self._epochs.values()],
                    reviews=[self._reviews[k].row() for k in sorted(self._reviews)])
        return json.dumps(data, sort_keys=True, separators=(',', ':')).encode()

    @classmethod
    def unpack(cls, raw, expected):
        if (type(raw) is not bytes or len(raw) > (32 << 20) or not _pin(expected)
                or sha256(raw).hexdigest() != expected):
            raise ValueError('unverified credit')
        obj = parse_json(raw)
        if (type(obj) is not dict or type(obj.get('trials')) is not list
                or type(obj.get('reviews')) is not list):
            raise ValueError('invalid credit')
        result = cls(obj.get('scope'), half_life=obj.get('half_life'))
        events = []
        for rows, size, kind in ((obj['trials'], 6, Trial), (obj['reviews'], 5, Review)):
            for row in rows:
                if type(row) is not list or len(row) != size:
                    raise ValueError('invalid credit entry')
                item = kind(*row)
                events.append((item.epoch if kind is Trial else item.arrived, item))
        for _, item in sorted(events, key=lambda x: x[0]):
            if type(item) is Trial:
                result.register(item)
            else:
                result.review(item)
        if result.pack() != raw:
            raise ValueError('noncanonical credit')
        return result


class Mixture:
    """Compare short and lifetime predictions on the same paid observations.

    Storing the sequence of feedback matters. Replacing a provisional mark
    updates its loss but cannot rewrite what was predicted in the meantime.
    """
    def __init__(self, scope):
        self._scope = _name(scope)
        self._members = (Credit(scope), Credit(scope, half_life=None))
        self._events = []
        self._predictions = {}
        self._observations = {}
        self._pending = None

    def shares(self, epoch):
        if not _natural(epoch) or epoch < self._members[0]._clock:
            raise ValueError('cannot query past state')
        losses = [1., 1.]
        for key, review in self._observations.items():
            when, predictions = self._predictions[key]
            weight = 2.**(-(epoch-when-1)/3.)
            actual = review.right-4*review.wrong
            for i, estimate in enumerate(predictions):
                losses[i] += weight*(estimate-actual)**2
        # Inverse regularized loss, normalized. Equal losses give equal weight.
        return losses[1]/sum(losses), losses[0]/sum(losses)

    def select(self, needs, epoch, *, snapshot, scope):
        if self._pending is not None:
            raise ValueError('previous selection is open')
        self._members[0]._inputs(needs, snapshot, scope)
        forecasts = tuple(member.forecast(epoch) for member in self._members)
        weights = self.shares(epoch)

        def rank(n):
            value = sum(p(n.world)[1]*w for p, w in zip(forecasts, weights, strict=True))
            return -value, -n.count, n.world, n.cue
        choice = min(needs, key=rank)
        self._pending = epoch, snapshot, choice.world, choice.cue
        return choice

    def cancel(self):
        self._pending = None

    def register(self, trial):
        if type(trial) is not Trial:
            raise ValueError('expected trial')
        if self._pending is not None and self._pending != (
                trial.epoch, trial.before, trial.world, trial.cue):
            raise ValueError('different pending question')
        # Both selectors have exactly the information available at selection.
        # Neither the transition outcome nor the teacher answer is a feature.
        estimates = tuple(m.forecast(trial.epoch)(trial.world)[0] for m in self._members)
        for member in self._members:
            member.register(trial)
        self._predictions[trial.key] = trial.epoch, estimates
        self._events.append(trial.row())
        self._pending = None

    def review(self, feedback):
        if self._pending is not None:
            raise ValueError('complete selection before handling feedback')
        if not self._members[0].review(feedback):
            return False
        self._members[1].review(feedback)
        self._observations[feedback.key] = feedback
        self._events.append(feedback.row())
        return True

    def pack(self):
        if self._pending is not None:
            raise ValueError('open selection')
        return json.dumps(dict(schema='vw-ep2-1', scope=self._scope, events=self._events),
                          sort_keys=True, separators=(',', ':')).encode()

    @classmethod
    def unpack(cls, raw, expected):
        if (type(raw) is not bytes or len(raw) > (32 << 20) or not _pin(expected)
                or sha256(raw).hexdigest() != expected):
            raise ValueError('unverified mixture')
        doc = parse_json(raw)
        if doc.get('schema') != 'vw-ep2-1' or type(doc.get('events')) is not list:
            raise ValueError('invalid mixture')
        result = cls(doc.get('scope'))
        for row in doc['events']:
            if type(row) is not list or len(row) not in (5, 6):
                raise ValueError('invalid mixture event')
            if len(row) == 6:
                result.register(Trial(*row))
            else:
                result.review(Review(*row))
        if result.pack() != raw:
            raise ValueError('noncanonical mixture')
        return result
