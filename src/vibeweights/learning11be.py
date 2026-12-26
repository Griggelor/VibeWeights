"""Private, two-subject online learners. No scorer, file access or parent writes."""
from dataclasses import dataclass

import numpy as np


SIGNALS = ("wake", "repeat", "cycle", "error", "reflect", "dream", "swapped", "partner")
ARMS = SIGNALS + ("random", "learned", "without_swap")
STEPS = (0, 1, 4, 16)


def probability(logit):
    return 0.5 + 0.5 * np.tanh(logit / 2)


def predict(weights, x):
    return probability(weights @ x.T)


def reflect(weights, seen, labels):
    """One and four gradient refinements of a private copy using only observations."""
    current = weights
    for step in range(4):
        residuals = labels - predict(current, seen)
        current = current + 1.6 * (residuals @ seen) / len(seen)
        if step == 0:
            once = current
    return once, current


def neighbour(seen, labels, questions):
    """Alternative local teacher. A half-count prior handles an unseen subject."""
    similarity = np.exp(-2 * ((questions[:, None] - seen) ** 2).sum(axis=-1))
    return (similarity @ labels + 0.5) / (similarity.sum(axis=1) + 1)


def propose(weights, seen, labels, questions, cycle):
    """Two counterfactual questions. Ask both partners, keep simulations ephemeral."""
    once, deep = reflect(weights, seen, labels)
    direct = predict(weights, seen)
    worst = np.abs(labels - direct).argmax(axis=1)
    q = predict(deep, questions)
    local = neighbour(seen, labels, questions)
    # Choose the question with the greatest partner disagreement.
    rows = np.arange(len(weights))
    chosen = np.abs(q - local).argmax(axis=1)
    real = np.broadcast_to(seen[-1], weights.shape)
    dream = questions[chosen]
    x = np.stack((real, real, np.broadcast_to(seen[cycle], weights.shape),
                  seen[worst], real, dream, dream, dream), axis=1)
    latest = np.full(len(weights), labels[-1])
    target = np.stack((direct[:, -1], latest, np.full_like(latest, labels[cycle]),
                       labels[worst], predict(deep, seen[-1:])[:, 0],
                       q[rows, chosen], q[rows, 1 - chosen], local[chosen]), axis=1)
    current = probability((weights[:, None] * x).sum(axis=-1))
    residual = target - current
    changes = 1.2 * residual[:, :, None] * x
    changes[:, 0] = 0  # exact no-op, including for different BLAS reductions
    # Fixed identities convey provenance, never which subject or its true rule.
    flags = np.broadcast_to(np.eye(len(SIGNALS)), (*target.shape, len(SIGNALS)))
    evidence = np.stack((np.abs(residual), residual**2, np.abs(current - 0.5),
                         np.abs(target - 0.5), (x*x).sum(axis=-1),
                         np.abs(probability((deep[:, None] * x).sum(axis=-1)) - current),
                         np.full_like(current, 1 / len(seen))), axis=-1)
    features = np.concatenate((flags, evidence), axis=-1)
    return changes, features, once, deep, chosen


@dataclass(frozen=True)
class Record:
    awake: np.ndarray
    once: np.ndarray
    deep: np.ndarray
    changes: np.ndarray
    features: np.ndarray
    guesses: np.ndarray
    picks: np.ndarray
    question: np.ndarray


def course(initial, observed, labels, questions, seed, strategy=None):
    """All arms have equal compute slots. No test points or test labels accepted."""
    if (initial.ndim != 1 or labels.shape != (16,) or observed.shape != (16, len(initial))
            or questions.shape != (16, 2, len(initial))):
        raise ValueError("course budget")
    if not np.isin(labels, (0, 1)).all():
        raise ValueError("observation")
    if any(not np.isfinite(a).all() for a in (initial, observed, questions)):
        raise ValueError("sensor")
    if strategy is not None and (strategy.shape != (len(SIGNALS)+7,) or not np.isfinite(strategy).all()):
        raise ValueError("strategy")
    rng = np.random.default_rng(seed)
    weights = np.tile(initial, (len(ARMS), 1))
    history = []
    for i, x in enumerate(observed):
        awake = weights + 1.2 * (labels[i] - predict(weights, x))[:, None] * x
        # Alternate subjects by revisiting the preceding observation.
        cycle = max(0, i - 1)
        changes, features, once, deep, question = propose(
            awake, observed[:i+1], labels[:i+1], questions[i], cycle)
        if strategy is None:
            strategy = np.zeros(features.shape[-1])
        guesses = features @ strategy
        # Compare signal options only; wake itself is a diagnostic.
        ranked = guesses[:, 1:].argmax(axis=1) + 1
        clean = guesses[ARMS.index("without_swap")].copy()
        clean[[0, SIGNALS.index("swapped")]] = -np.inf
        picks = np.array([*range(len(SIGNALS)), rng.integers(1, len(SIGNALS)),
                          ranked[ARMS.index("learned")], clean.argmax()])
        weights = awake + changes[np.arange(len(ARMS)), picks]
        history.append(Record(awake, once, deep, changes, features, guesses, picks, question))
    return history


def fit(features, gains):
    """Development-only ridge fit of immediate Brier gain for a proposed signal."""
    if features.ndim != 2 or gains.shape != (len(features),):
        raise ValueError("fit dimensions")
    return np.linalg.solve(features.T @ features + np.eye(features.shape[1]), features.T @ gains)
