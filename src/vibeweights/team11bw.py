"""BP/BV lab snapshot. Every detector belongs to an exact solo-head revision."""
from hashlib import sha256
from struct import pack, unpack_from

import numpy as np
if __package__:
    from .population11bn import Population
    from .routing11bt import Router
else:
    from population11bn import Population
    from routing11bt import Router


def solo(population, key):
    group = Population(population.base)
    if group.add(population._heads[key]) != key:
        raise ValueError('inconsistent membership')
    return group.encode()


def encode(model, detectors):
    group = Population.decode(model)
    if not group.keys or set(group.keys) != set(detectors):
        raise ValueError('missing or extra decision')
    body = bytearray(b'VWM1' + pack('<I', len(model)) + model)
    for key in group.keys:
        detector = detectors[key]
        if type(detector) is not bytes:
            raise ValueError('missing decision')
        Router(solo(group, key), detector)
        body += pack('<I', len(detector)) + detector
    return bytes(body) + sha256(body).digest()


class Team:
    def __init__(self, record):
        if (type(record) is not bytes or len(record) < 40 or record[:4] != b'VWM1'
                or sha256(record[:-32]).digest() != record[-32:]):
            raise ValueError('damaged team')
        end = 8 + unpack_from('<I', record, 4)[0]
        self.group = Population.decode(record[8:end])
        self.rules = {}
        self.detectors = {}
        for key in self.group.keys:
            if end + 4 > len(record)-32:
                raise ValueError('missing decision length')
            size = unpack_from('<I', record, end)[0]
            start, end = end + 4, end + 4 + size
            self.detectors[key] = record[start:end]
            self.rules[key] = Router(solo(self.group, key), record[start:end])
        if not self.rules or end != len(record)-32:
            raise ValueError('incomplete team')

    def predict(self, x, *, next_allowed=True):
        """Reference implementation. Evaluate all solo checks before dispatch."""
        if type(next_allowed) is not bool:
            raise ValueError('invalid fallback policy')
        x = np.asarray(x)
        scores = self.group.base.scores(x)
        owner = np.zeros(len(x), dtype=np.int32)
        best = np.zeros(len(x))
        original = None if next_allowed else self.group.predict(x)[1]
        for i, (key, rule) in enumerate(self.rules.items(), 1):
            values, active = rule.predict(x)
            if original is not None:
                active &= np.asarray(original, dtype=object) == key
            g = rule.gate
            margin = np.einsum('ij,j->i', x.astype(float), g[:-1]) + g[-1]
            take = active & (margin > best)
            scores[take] = values[take]
            owner[take] = i
            best[take] = margin[take]
        return scores, owner
