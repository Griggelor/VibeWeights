"""Choose among private output channels using only paid observations."""
import numpy as np
from .school10 import require


def order(votes, shuffled, mode):
    require(mode in ('distance', 'disagree', 'random') and
            sorted(shuffled) == list(range(len(votes))), 'invalid question pool')
    def score(i):
        if mode == 'distance':
            return float(np.ptp(votes[i]))
        if mode == 'disagree':
            return int(np.ptp((votes[i] >= .5).astype(int)))
        return 0
    return sorted(shuffled, key=score, reverse=True)


def select(votes, journal, first):
    """Tie priority is external randomness fixed before seeing answers."""
    indices = [i for i, y in journal]
    require(len(indices) == len(set(indices)) and
            all(0 <= i < len(votes) and y in (0, 1) for i, y in journal),
            'invalid reply')
    if not journal:
        return first, 0.
    y = np.array([label for _, label in journal])[:, None]
    loss = ((votes[indices]-y)**2).mean(axis=0)
    winner = min(range(len(loss)), key=lambda k: (loss[k], k != first))
    return winner, float(loss[winner])
