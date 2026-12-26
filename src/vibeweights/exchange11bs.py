"""Small, inherited estimates for competing acoustic specialists (lab only)."""
from dataclasses import dataclass
from hashlib import sha256
import json
import struct

import numpy as np

from .capsule11bo import import_head
from .population11bn import Population

ARMS = ('inherited', 'current', 'fixed', 'random', 'isolated')
_HEADER = struct.Struct('<4sIqq')


@dataclass(frozen=True)
class Experience:
    visits: int = 0
    half: int = 0
    full: int = 0

    def encode(self):
        if (any(type(x) is not int for x in (self.visits, self.half, self.full))
                or self.visits < 0 or self.visits % 3
                or max(abs(self.half), abs(self.full)) > 135*self.visits):
            raise ValueError('invalid experience')
        body = _HEADER.pack(b'VWX1', self.visits, self.half, self.full)
        return body + sha256(body).digest()

    @classmethod
    def decode(cls, record):
        if type(record) is not bytes or len(record) != _HEADER.size+32:
            raise ValueError('invalid experience record')
        _, *fields = _HEADER.unpack(record[:-32])
        result = cls(*fields)
        if record != result.encode():
            raise ValueError('damaged experience')
        return result


@dataclass(frozen=True)
class Handoff:
    model: bytes
    members: tuple
    experience: bytes
    digest: bytes

    @classmethod
    def pack(cls, model, members, experience):
        if type(members) is not tuple or len(members) != 3:
            raise ValueError('invalid slots')
        Experience.decode(experience)
        if tuple(sorted(k for k in members if k is not None)) != Population.decode(model).keys:
            raise ValueError('inconsistent membership')
        meta = json.dumps(members, separators=(',', ':')).encode()
        return cls(model, members, experience, sha256(sha256(model).digest()+experience+meta).digest())

    def unpack(self):
        if self != self.pack(self.model, self.members, self.experience):
            raise ValueError('damaged handoff')
        return self.model, self.members, self.experience


def exchange(state, offers, features, labels, arm, lottery):
    """Use only the six offers, received weights and this generation's local checks."""
    record, members, experience = state.unpack()
    parent = Population.decode(record)
    history = Experience.decode(experience)
    x, y = np.asarray(features), np.asarray(labels)
    if (arm not in ARMS or type(lottery) is not int or lottery not in range(3)
            or len(members) != 3 or tuple(sorted(k for k in members if k is not None)) != parent.keys
            or len(offers) != 3 or any(len(pair) != 2 for pair in offers)
            or x.shape not in ((135, 480), (75, 480)) or y.shape != (len(x),) or y.dtype.kind not in 'iu'
            or (y < 0).any() or (y > 9).any()):
        raise ValueError('invalid private check or membership')
    base = parent.predict(x)[0].argmax(1) == y
    gains = np.zeros((3, 2), dtype=int)
    trials = {}
    for partner, pair in enumerate(offers):
        for method, capsule in enumerate(pair):
            group, key = import_head(parent, capsule)
            prior = members[partner]
            if prior is not None:
                group.forget(prior)
            hits = group.predict(x)[0].argmax(1) == y
            gains[partner, method] = hits.sum() - base.sum()
            trials[partner, method] = (group.encode(), key)
    score = gains.copy()
    if arm == 'inherited' and history.visits:
        score = score * history.visits + np.array([history.half, history.full])
    candidates = [(p, m) for p, m in trials
                  if (arm != 'random' or p == lottery)
                  and (arm != 'fixed' or m == 1) and arm != 'isolated'
                  and gains[p, m] > 0 and score[p, m] > 0]
    choice = max(candidates, key=lambda pair: score[pair], default=None)
    next_members = list(members)
    if choice is not None:
        record, next_members[choice[0]] = trials[choice]
    updated = Experience(history.visits+3, history.half+int(gains[:, 0].sum()),
                         history.full+int(gains[:, 1].sum()))
    return Handoff.pack(record, tuple(next_members), updated.encode()), dict(
        gains=gains.tolist(), choice=choice, prior_hits=int(base.sum()))
