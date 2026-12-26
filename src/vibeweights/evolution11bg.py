"""Private BG2 replay filter and mutation experiments, independent of exam data."""
import numpy as np

from .learning11be import SIGNALS, predict, probability, propose

N_SIGNAL = len(SIGNALS)
N_RULE = N_SIGNAL + 7
N_BANK = 3
N_TOTAL = N_RULE + N_BANK
SEARCH = ("bank", "selection", "joint", "restart")
N_CANDIDATES = 7


def candidates(previous, origin, noise):
    """Same draws and evaluation count. Restart has no inheritance from prior rounds."""
    if (previous.shape != (len(SEARCH), N_TOTAL) or origin.shape != (N_TOTAL,)
            or noise.shape != (N_CANDIDATES-1, N_TOTAL)):
        raise ValueError("population")
    delta = np.zeros((len(SEARCH), N_CANDIDATES, N_TOTAL))
    delta[:, 1:] = noise * np.r_[np.full(N_RULE, .002), np.ones(N_BANK)]
    delta[0, :, :N_RULE] = 0
    delta[1, :, N_RULE:] = 0
    base = previous.copy()
    base[-1] = origin
    return base[:, None] + delta


def select(population, losses):
    if (population.shape != (len(SEARCH), N_CANDIDATES, N_TOTAL)
            or losses.shape != population.shape[:2] or not np.isfinite(losses).all()):
        raise ValueError("score")
    winners = losses.argmin(axis=1)
    return population[np.arange(len(SEARCH)), winners], winners


def replay(awake, deep, seen, labels, initial_errors, bank):
    """Eligibility concerns error rehearsal only. No simulated answers may enter."""
    age = np.arange(len(seen)-1, -1, -1) / 16
    strength = np.sum(seen**2, axis=1)
    scores = (bank[:, :1] * age + bank[:, 1:2] * (initial_errors - .5)
              + bank[:, 2:3] * (strength - 1))
    eligible = scores >= 0
    eligible[:, -1] = True
    p = predict(awake, seen)
    chosen = np.where(eligible, np.abs(labels - p), -1).argmax(axis=1)
    item = seen[chosen]
    current = p[np.arange(len(awake)), chosen]
    target = labels[chosen]
    gap = target - current
    reflected = probability(np.sum(deep * item, axis=1))
    evidence = np.stack((np.abs(gap), gap**2, np.abs(current-.5), np.abs(target-.5),
                         strength[chosen], np.abs(reflected-current),
                         np.full_like(current, 1/len(seen))), axis=1)
    return 1.2 * gap[:, None] * item, evidence, chosen, eligible


def teach(weights, rules, x, labels, questions, forced=None):
    """One block per field. Neither prior-field records nor external scores enter."""
    n, width = weights.shape
    if (rules.shape != (n, N_TOTAL) or x.shape != (16, width) or labels.shape != (16,)
            or questions.shape != (16, 2, width) or not np.isin(labels, (0, 1)).all()
            or any(not np.isfinite(a).all() for a in (weights, rules, x, questions))):
        raise ValueError("block")
    if forced is None:
        forced = np.full(n, -1)
    if forced.shape != (n,) or not np.isin(forced, np.arange(-1, N_SIGNAL)).all():
        raise ValueError("override")
    initial_errors = np.empty((n, 16))
    snapshots = [weights]
    choices, bank_size = [], []
    for i, row in enumerate(x):
        gap = labels[i] - predict(weights, row)
        initial_errors[:, i] = np.abs(gap)
        awake = weights + 1.2 * gap[:, None] * row
        seen, outcomes = x[:i+1], labels[:i+1]
        changes, features, _, deep, _ = propose(awake, seen, outcomes, questions[i], max(i-1, 0))
        update, evidence, _, mask = replay(
            awake, deep, seen, outcomes, initial_errors[:, :i+1], rules[:, N_RULE:])
        err = SIGNALS.index("error")
        changes[:, err] = update
        features[:, err, N_SIGNAL:] = evidence
        value = (features * rules[:, None, :N_RULE]).sum(axis=2)
        chosen = np.where(forced >= 0, forced, 1 + value[:, 1:].argmax(axis=1))
        weights = awake + changes[np.arange(n), chosen]
        choices.append(chosen)
        bank_size.append(mask.sum(axis=1))
        if i+1 in (1, 4, 16):
            snapshots.append(weights)
    return np.stack(snapshots), np.stack(choices), np.stack(bank_size)
