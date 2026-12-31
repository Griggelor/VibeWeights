"""Experimental, supervised specialisation based on paid ten-class mistakes."""
from dataclasses import dataclass, replace
from itertools import combinations

import numpy as np

from .portable11jg import decode, encode, pixels

ARMS = ('learn3', 'fixed2', 'learn2', 'fixed3', 'general', 'all45')
SCALE = 10_000_000


def ridge(images, targets):
    """Balanced targets. Compile the sender's own feature mean into the intercept."""
    x = pixels(images)
    origin = x.mean(axis=0)
    z = x - origin
    gram = z @ z.T
    penalty = np.trace(gram)/len(z)
    if not penalty > 0:
        raise ValueError('zero energy')
    weights = (z.T @ np.linalg.solve(gram + np.eye(len(x))*penalty, targets)).T
    augmented = np.column_stack((weights, -(weights @ origin)))
    return np.rint(augmented*SCALE).astype(np.int64)


def classroom(images, labels):
    x = pixels(images)
    if (not isinstance(labels, np.ndarray) or labels.shape != (len(x),)
            or labels.dtype.kind not in 'iu' or labels.min() < 0 or labels.max() >= 10):
        raise ValueError('bad labels')
    return x, labels.astype(np.int64, copy=False)


def local(images, labels):
    x, y = classroom(images, labels)
    if len(set(np.bincount(y, minlength=10))) != 1:
        raise ValueError('unbalanced local school')
    return ridge(x, np.eye(10)[y])


def observe(initial, applications):
    """The classifier receives no feedback until its predictions are committed."""
    from .portable11jg import apply
    x, y = classroom(*applications)
    bank = local(*initial)
    pred = apply(encode(b'JG1D', bank.shape[1]-1, (), bank), x)[:, 0]
    return pred, np.bincount(y*10 + pred, minlength=100).reshape(10, 10)


def requests(confusion):
    if (not isinstance(confusion, np.ndarray) or confusion.shape != (10, 10)
            or confusion.dtype.kind not in 'iu' or confusion.min() < 0
            or confusion.max() > 2**31):
        raise ValueError('invalid observations')
    counts = confusion.astype(np.int64)
    both = counts + counts.T
    digits = range(10)
    ranked = [sorted((j for j in digits if j != a), key=lambda j: (-both[a, j], j))
              for a in digits]
    def make(rule):
        return tuple((a, sum(1 << j for j in rule(a))) for a in digits)
    return {
        'learn3': make(lambda a: ranked[a][:2]),
        'fixed2': make(lambda a: [(a+1) % 10]),
        'learn2': make(lambda a: ranked[a][:1]),
        'fixed3': make(lambda a: [(a+1) % 10, (a+2) % 10]),
        'general': make(lambda a: [j for j in digits if j != a]),
        'all45': tuple((a, 1 << b) for a, b in combinations(digits, 2)),
    }


def teach(request, group):
    """Sender has its own 24 images per class, plus a request and nothing else."""
    dim, tasks, _ = decode(request, b'JG1Q')
    if not isinstance(group, np.ndarray) or group.shape != (10, 24, dim):
        raise ValueError('wrong teacher school')
    pixels(group.reshape(-1, dim))
    sign = np.repeat([1., -1.], 24).reshape(-1, 1)
    rows = []
    for a, mask in tasks:
        others = [i for i in range(10) if mask & (1 << i)]
        count, rest = divmod(24, len(others))
        blocks = [group[a]] + [group[i, :count + (j < rest)] for j, i in enumerate(others)]
        rows.append(ridge(np.vstack(blocks), sign)[0])
    return encode(b'JG1A', dim, tasks, np.array(rows))


@dataclass(frozen=True)
class Receiver:
    """A slot allows later withdrawal. No sender names, examples or fault flags."""
    request: bytes
    offers: tuple

    def __post_init__(self):
        d, tasks, _ = decode(self.request, b'JG1Q')
        if type(self.offers) is not tuple or len(self.offers) > 3:
            raise ValueError('offer budget')
        for packet in self.offers:
            if decode(packet, b'JG1A')[:2] != (d, tasks):
                raise ValueError('unrequested or incomplete offer')

    def without(self, slot, *, copies=False):
        if type(slot) is not int or not 0 <= slot < len(self.offers):
            raise ValueError('unknown slot')
        return replace(self, offers=tuple(v for k, v in enumerate(self.offers)
                                         if k != slot and not (copies and v == self.offers[slot])))

    def fuse(self, own, *, deduplicate=True):
        d, tasks, _ = decode(self.request, b'JG1Q')
        if not self.offers:
            return encode(b'JG1D', d, (), own), 0
        groups = [decode(data, b'JG1A')[2] for data in self.offers]
        fused = []
        unique = 0
        for rows in zip(*groups, strict=True):
            keys = {row.tobytes(): row for row in rows}
            unique += len(keys)
            fused.append(np.sum(list(keys.values()) if deduplicate else rows, axis=0))
        return encode(b'JG1D', d, tasks, np.vstack((own, fused))), unique
