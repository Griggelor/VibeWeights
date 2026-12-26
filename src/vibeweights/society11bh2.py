"""Private copies of BH1 pairs, with one optional peer message per recipient."""
from dataclasses import dataclass

import numpy as np

from .social11bh import competition

PEOPLE = np.arange(3)
MODES = ("00", "10", "01", "11", "ring", "shuffle", "replace")


@dataclass(frozen=True)
class Population:
    weights: np.ndarray
    preference: np.ndarray
    reliability: np.ndarray


def distribution(scores):
    exp = np.exp(scores - scores.max(axis=-1, keepdims=True))
    return exp / exp.sum(axis=-1, keepdims=True)


def learn(start, x, target, steps, rate):
    """Residual head with hard supervision or a frozen teacher distribution."""
    if (x.ndim != 2 or x.shape[1] != 50 or not len(x) or target.shape != x.shape
            or not np.isfinite(target).all() or np.any(target < 0)
            or not np.allclose(target.sum(axis=1), 1.) or not np.isfinite(x).all()):
        raise ValueError("training signal")
    weights = start.copy()
    for _ in range(steps):
        prediction = distribution(6*x + x @ weights.T)
        weights += rate * ((target - prediction).T @ x) / len(x)
    return weights


def seed_population(x, labels, seed):
    if (x.shape != (96, 50) or labels.shape != (96,) or
            not np.isin(labels, np.arange(38, 50)).all()):
        raise ValueError("private examples")
    rng = np.random.default_rng(seed)
    groups = rng.permutation(96).reshape(6, 16)
    weights = [learn(np.zeros((50, 50)), x[g], np.eye(50)[labels[g]], 18, 3.)
               for g in groups]
    return Population(np.stack(weights).reshape(3, 2, 50, 50), np.full(3, .5), np.zeros(3))


def reports(weights, x, mode):
    if mode not in MODES or weights.shape != (3, 2, 50, 50):
        raise ValueError("communication")
    inner = mode not in ("00", "01")
    results = [competition(x, pair, inner) for pair in weights]
    logits, chosen = map(np.stack, zip(*results))
    return logits, chosen


def misroute(size, seed=None):
    if size < 2:
        raise ValueError("no derangement")
    order = np.random.default_rng(102000+size if seed is None else seed).permutation(size)
    route = np.empty_like(order)
    route[order] = np.roll(order, 1)
    return route


def relay(logits, reliability, preference, mode, shuffle_seed=None):
    """Two offers, one acceptance. Blocked receivers can only see their own vector."""
    if mode not in MODES:
        raise ValueError("communication")
    social = mode not in ("00", "10")
    senders = (PEOPLE[:, None] + np.array([1, 2])) % 3
    if not social:
        senders = np.repeat(PEOPLE[:, None], 2, axis=1)
    offers = logits[senders]
    if mode == "shuffle":
        offers = offers[:, :, misroute(logits.shape[1], shuffle_seed)]
    top = np.partition(offers, -2, axis=-1)
    certainty = np.tanh((top[..., -1] - top[..., -2])/2)
    mix = preference[:, None, None]
    rank = (1-mix)*certainty + mix*reliability[senders, None]
    pick = rank.argmax(axis=1)
    if mode == "ring":
        pick[:] = 0
    if mode == "replace":
        pick = 1 - pick
    rows = PEOPLE[:, None]
    source = senders[rows, pick]
    msg = offers[rows, pick, np.arange(logits.shape[1])]
    return .5 * (logits + msg), source


def communicate(state, x, mode):
    logits, chosen = reports(state.weights, x, mode)
    result, source = relay(logits, state.reliability, state.preference, mode)
    return result, source, chosen


def advance(state, calibration, unlabelled, mode):
    """First select a local gate, then distil simultaneously from frozen reports."""
    x, y = calibration
    if (x.shape != (24, 50) or y.shape != (24,) or not np.isin(y, np.arange(38, 50)).all()
            or unlabelled.shape != (16, 50)):
        raise ValueError("generation")
    logits, _ = reports(state.weights, x, mode)
    reliability = (logits.argmax(axis=-1) == y).mean(axis=1)
    choices = np.clip(state.preference + np.array([[0.], [-.3], [.3]]), 0., 1.)
    loss = []
    for option in choices:
        pooled, _ = relay(logits, reliability, option, mode)
        p = distribution(pooled)
        loss.append(((p-np.eye(50)[y])**2).sum(axis=-1).mean(axis=1))
    preference = choices[np.argmin(loss, axis=0), PEOPLE]
    teachers = Population(state.weights, preference, reliability)
    pooled, source, chosen = communicate(teachers, unlabelled, mode)
    # The targets are simulations. No query for an independent label occurs here.
    targets = distribution(1.3*pooled)
    children = np.stack([[learn(head, unlabelled, goals, 6, 2.)
                          for head in pair] for pair, goals in zip(state.weights, targets, strict=True)])
    return Population(children, preference, reliability), source, chosen
