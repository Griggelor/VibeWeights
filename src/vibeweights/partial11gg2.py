"""Local FT decisions from a censored count. No interpretation of specific counts in fit."""
from fractions import Fraction

import numpy as np

from .local11gd import UNIT, WORDS
from .meaning11ft import ACTIONS

ARMS = ('vote', 'threshold', 'sum', 'mean', 'smooth', 'learned')


def hist(lessons, word):
    if type(word) is not str or word not in WORDS:
        raise ValueError('unknown activity')
    counts = [[0]*6 for _ in ACTIONS]
    for w, a, k in lessons:
        if (type(w) is not str or w not in WORDS or type(a) is not str or a not in ACTIONS
                or type(k) is not int or not 0 <= k <= 5):
            raise ValueError('invalid visible outcome')
        if w == word:
            counts[ACTIONS.index(a)][k] += 1
    return counts


def features(counts):
    # Signed count and signed share of each outcome. Integer grid to
    # reproduce the exact regression independently on a different runtime.
    if (type(counts) not in (tuple, list) or len(counts) != 2 or
            any(type(row) not in (tuple, list) or len(row) != 6 or
                any(type(x) is not int or x < 0 for x in row) for row in counts)):
        raise ValueError('invalid visible histogram')
    a, b = counts
    n = sum(a)+sum(b)
    delta = [x-y for x, y in zip(a, b, strict=True)]
    return [60*x for x in delta]+[round(Fraction(60*x, 1+n)) for x in delta]


def fit(samples):
    """Fairly randomized action. s*(2*r-2) is unbiased for the visible gain."""
    inputs, targets = [], []
    for history, probe in samples:
        word, action, reward = probe
        hist((probe,), word)
        inputs.append(features(hist(history, word)))
        targets.append((1 if action == ACTIONS[0] else -1)*(2*reward-2))
    if not inputs or not any(any(row) for row in inputs):
        raise ValueError('no informative training input')
    x = np.asarray(inputs, dtype=np.float64)/60
    beta = np.linalg.solve(x.T@x + np.eye(12)*8, x.T@np.asarray(targets))
    return [round(UNIT*float(v)) for v in beta]


def estimate(model, counts):
    if type(model) is not list or len(model) != 12 or any(type(v) is not int for v in model):
        raise ValueError('invalid GG2 model')
    value = sum(c*x for c, x in zip(model, features(counts), strict=True))
    return min(5*UNIT, max(-5*UNIT, round(Fraction(value, 60))))


def score(model, lessons, word):
    """Millionths of an expected visible hit, positive or tied favors check."""
    return estimate(model, hist(lessons, word))


def scores(model, lessons, word):
    lessons = tuple(lessons)
    a, b = hist(lessons, word)
    delta = [x-y for x, y in zip(a, b, strict=True)]
    x, y = [sum(i*n for i, n in enumerate(row)) for row in (a, b)]
    m, n = sum(a), sum(b)
    # Two pseudo-observations per arm at the pooled mean over all activities.
    prior = Fraction(2*sum(row[2] for row in lessons), len(lessons) or 1)
    return dict(vote=delta[3]-delta[1], threshold=sum(delta[3:])-delta[1], sum=x-y,
                mean=x*(n or 1)-y*(m or 1),
                smooth=int(((x+prior)*(n+2)-(y+prior)*(m+2))*len(lessons)),
                learned=estimate(model, (a, b)))
