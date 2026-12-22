"""Private alternatives can request evidence. Predictions cannot serve as labels."""
import numpy as np
from .school10 import require


def choose(votes, labels, floor=3):
    """Select a predictor unless every available one incurred too many errors."""
    p = np.asarray(votes)
    y = np.asarray(labels)
    require(p.ndim == 2 and p.shape[1] and np.isfinite(p).all()
            and y.shape == (len(p),) and np.isin(y, [0, 1]).all(), 'invalid observations')
    if not len(p):
        return None, None
    errors = ((p >= .5) != y[:, None]).sum(axis=0)
    losses = ((p-y[:, None])**2).sum(axis=0)
    best = int(np.argmin(losses))
    return best, int(errors.min()) >= floor


def questions(x, predict, key, mode, n=12):
    """Settle competing explanations and probe points of risky agreement."""
    require(mode in ('distance', 'challenge', 'random') and 0 < n <= len(x), 'bad inquiry')
    p = predict(x)
    rng = np.random.default_rng(key)
    shuffled = rng.permutation(len(x)).tolist()
    split = sorted(shuffled, key=lambda i: -float(np.ptp(p[i])))
    if mode == 'distance':
        return split[:n], p, 0
    if mode == 'random':
        return shuffled[:n], p, 0
    # Invent rival forecasts by reflecting one coordinate within the observed
    # range. These guesses prioritize queries and never become teaching targets.
    alternatives = np.tile(x, (x.shape[1], 1))
    for j in range(x.shape[1]):
        alternatives[j*len(x):(j+1)*len(x), j] = x[:, j].max()+x[:, j].min()-x[:, j]
    hypotheses = predict(alternatives).reshape(x.shape[1], len(x), -1)
    disagreement = (np.abs(hypotheses-p[None, :, :]) > .5).mean(axis=(0, 2))
    agree = np.all((p >= .5) == (p[:, :1] >= .5), axis=1)
    # Favor a consensus near its decision boundary if alternatives are tied.
    risk = disagreement+.15*(1.-np.abs(2*p-1).mean(axis=1))
    ids = split[:n//3]
    risky = sorted([i for i in shuffled if agree[i] and i not in ids],
                   key=lambda i: -float(risk[i]))[:n//2]
    ids += risky
    ids += [i for i in shuffled if i not in ids][:n-len(ids)]
    require(len(set(ids)) == n, 'duplicate question')
    return ids, p, len(risky)
