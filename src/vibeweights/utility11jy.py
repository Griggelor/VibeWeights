"""Estimate the marginal gain and damage of individual donor rows on local lessons."""
from dataclasses import dataclass

import numpy as np

from . import partial11ju as ju
from .confirm11jx import confirm

# Units of one quarter of the own row. An experimental grid, not a model limit.
LEVELS = (0, 1, 2, 4, 8)


def _signed(x, ndim, lo, hi):
    if (type(x) is not np.ndarray or x.dtype.kind != 'i' or x.ndim != ndim or not x.size
            or int(x.min()) < lo or int(x.max()) > hi):
        raise ValueError('integer array outside expected range')


def _bank(bank, shape):
    _signed(bank, 2, -32768, 32768)
    if bank.shape != shape:
        raise ValueError('incompatible bank')


def _slots(ids, bank):
    _signed(ids, 1, -1, len(bank)-1)
    valid = ids[ids >= 0]
    if (ids.shape != (len(bank),) or len(np.unique(valid)) != len(valid)
            or not bank[valid].any(axis=1).all()):
        raise ValueError('invalid partial assignment')


def _normalize(total, original):
    out = ju.unit(total)
    empty = ~total.any(axis=1)
    out[empty] = original[empty]
    return out


def _scores(samples, head):
    return (samples.astype(np.float64) @ head.astype(np.float64).T).astype(np.int64)


def effects(own, bank, ids, exam, gold):
    """Count changes versus the local classifier, modifying one assigned row at a time."""
    _signed(own, 2, -32768, 32768)
    n, width = own.shape
    _bank(bank, own.shape)
    _slots(ids, bank)
    _signed(exam, 2, 0, 1024)
    _signed(gold, 1, 0, n-1)
    if (n < 2 or exam.shape != (len(gold), width) or width*32768*1024 >= 2**53):
        raise ValueError('invalid held-out cases')
    counts = np.zeros((n, len(LEVELS), 2), dtype=np.int64)
    chosen = np.flatnonzero(ids >= 0)
    if not len(chosen):
        return counts
    scores = _scores(exam, own)
    winners = scores.argmax(axis=1)
    correct = winners == gold
    where = np.arange(len(gold))
    # Only the previous winner and the best *other* class can matter.
    masked = scores.copy()
    masked[where, winners] = np.iinfo(np.int64).min
    runner = masked.argmax(axis=1)
    other = np.where(winners[:, None] == chosen, runner[:, None], winners[:, None])
    rival = scores[where[:, None], other]
    before = own[chosen].astype(np.int64)
    added = bank[ids[chosen]].astype(np.int64)
    for k, scale in enumerate(LEVELS[1:], 1):
        replacement = _normalize(4*before + scale*added, before)
        new = _scores(exam, replacement)
        takes = (new > rival) | ((new == rival) & (chosen < other))
        now = np.where(takes, chosen, other) == gold[:, None]
        counts[chosen, k, 0] = (now & ~correct[:, None]).sum(axis=0)
        counts[chosen, k, 1] = (~now & correct[:, None]).sum(axis=0)
    return counts


@dataclass(frozen=True)
class Local:
    lessons: np.ndarray
    own: np.ndarray
    cutoff: int

    @classmethod
    def fit(cls, lessons):
        head = ju.unit(ju.ridge(lessons))
        return cls(lessons, head, ju.calibrate(lessons))


def prepare(samples):
    """Return full and three held-out fits. Remove entire held columns before fitting."""
    _signed(samples, 3, 0, 1024)
    n, count, d = samples.shape
    if n < 2 or count % 6 or not samples.any(axis=2).all() or d*32768**2 >= 2**53:
        raise ValueError('expected three splittable groups of nonempty lessons')
    samples = samples.astype(np.int64, copy=True)
    samples.setflags(write=False)
    folds = []
    for i in range(3):
        held = np.arange(count) % 3 == i
        folds.append((Local.fit(samples[:, ~held]), samples[:, held].reshape(-1, d),
                      np.repeat(np.arange(n), int(held.sum()))))
    return Local.fit(samples), tuple(folds)


def assigned(own, received, cutoff):
    """JU partial matching, with ties broken by contents instead of delivery order."""
    if type(cutoff) is not int or abs(cutoff) > 2**48:
        raise ValueError('unbound cutoff')
    _bank(received, own.shape)
    order = np.asarray(sorted(range(len(received)),
                              key=lambda j: received[j].astype('<i4').tobytes()))
    bank = received[order]
    gain = np.maximum(0, ju.products(own, bank)-cutoff)
    gain[:, ~bank.any(axis=1)] = 0
    ids = ju.optimal(np.eye(len(gain), dtype=np.int64), gain.T)
    return np.where(gain[np.arange(len(gain)), ids] > 0, order[ids], -1)


def proposal(local, received):
    ids = assigned(local.own, received, local.cutoff)
    tests = confirm(local.lessons, received, ids)
    return ids, tests['split'] >= 0, tests['mutual'] >= 0


@dataclass(frozen=True)
class Evidence:
    bank: np.ndarray
    ids: np.ndarray
    split: np.ndarray
    mutual: np.ndarray
    direct: np.ndarray
    pooled: np.ndarray
    counts: np.ndarray
    observed: int

    def choose(self, price=1, mode='both'):
        if type(price) is not int or price < 1 or mode not in ('both', 'group', 'single'):
            raise ValueError('invalid loss price or estimator')
        scales = np.zeros(len(self.bank), dtype=np.int64)
        for i in np.flatnonzero(self.ids >= 0):
            group = int(self.split[i])
            size = max(1, int(self.counts[group]))
            # Python integers preserve exact ties for arbitrary positive prices.
            def profit(pair):
                return int(pair[0]) - price*int(pair[1])
            def score(k):
                personal = 0 if mode == 'group' else size*profit(self.direct[i, k])
                pooled = 0 if mode == 'single' else 3*profit(self.pooled[group, k])
                return personal + pooled
            scales[i] = LEVELS[max(range(len(LEVELS)), key=score)]
        return scales


def estimate(prepared, bank):
    """Match and evaluate in folds first. The final assignment cannot affect any fold."""
    full, folds = prepared
    _bank(bank, full.own.shape)
    bank = bank.astype(np.int64, copy=True)
    bank.setflags(write=False)
    totals = np.zeros((2, len(LEVELS), 2), dtype=np.int64)
    counts = np.zeros(2, dtype=np.int64)
    history = []
    for local, questions, labels in folds:
        ids, split, _ = proposal(local, bank)
        changes = effects(local.own, bank, ids, questions, labels)
        history.append((ids, changes))
        for group in range(2):
            selected = (ids >= 0) & (split == group)
            totals[group] += changes[selected].sum(axis=0)
            counts[group] += selected.sum()
    ids, split, mutual = proposal(full, bank)
    personal = np.zeros((len(ids), len(LEVELS), 2), dtype=np.int64)
    for previous, changes in history:
        same = (ids >= 0) & (previous == ids)
        personal[same] += changes[same]
    return Evidence(bank, ids, split, mutual, personal, totals, counts, int(counts.sum()))


def compile_head(own, contributions):
    """Combine only retained contributions. Reject repeated row multisets and self-copies."""
    _signed(own, 2, -32768, 32768)
    def key(rows):
        return tuple(sorted(row.astype('<i4').tobytes() for row in rows))
    seen = {key(own)}
    total = 4*own.astype(np.int64)
    used = np.zeros(len(own), dtype=bool)
    for bank, ids, scales in contributions:
        _bank(bank, own.shape)
        _slots(ids, bank)
        _signed(scales, 1, 0, max(LEVELS))
        if (scales.shape != ids.shape or not np.isin(scales, LEVELS).all()
                or (scales[ids < 0] != 0).any()):
            raise ValueError('invalid contribution strength')
        identity = key(bank)
        if identity in seen:
            raise ValueError('duplicate evidence')
        seen.add(identity)
        selected = scales > 0
        used |= selected
        total[selected] += bank[ids[selected]].astype(np.int64)*scales[selected, None]
    result = own.astype(np.int64)
    if used.any():
        result[used] = _normalize(total[used], result[used])
    return result
