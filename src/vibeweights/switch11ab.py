"""Choice after a return: retain the remembered route until two witnesses agree."""
import numpy as np


def select(predictions, prior, excluded=()):
    """Choose an unlabeled case with the greatest difference in predictions."""
    p = np.asarray(predictions, float)
    if p.ndim != 2 or p.shape[1] != 2 or not len(p):
        raise ValueError('expected two forecasts per case')
    score = np.abs(p[:, 1] - p[:, 0]).copy()
    score[list(excluded)] = -1
    if np.max(score) < 0:
        raise ValueError('no unused question')
    return int(np.argmax(score))


def vote(prediction, answer, prior):
    """An exact tie is inconclusive, not a vote for either route."""
    losses = (np.asarray(prediction, float) - float(answer)) ** 2
    if np.isclose(losses[0], losses[1]):
        return None
    return int(np.argmin(losses))


def decide(prior, predictions, answers, mode):
    p = np.asarray(predictions, float)
    y = np.asarray(answers, float)
    if p.shape != (len(y), 2) or prior not in (0, 1):
        raise ValueError('invalid observations')
    if mode == 'context':
        return prior
    if mode == 'error':
        loss = ((p - y[:, None]) ** 2).sum(axis=0)
        return prior if np.isclose(loss[0], loss[1]) else int(np.argmin(loss))
    if mode == 'confirm':
        other = 1-prior
        votes = [vote(a, b, prior) for a, b in zip(p, y)]
        return other if len(votes) >= 2 and votes[0] == other and votes[1] == other else prior
    raise ValueError('unknown mode')


def replay(prior, predictions, answers, omit=None, state=None):
    """Rebuild an incremental journal without the withdrawn response."""
    records = [] if state is None else [(p, y) for p, y in state['records']]
    if state is not None and state['prior'] != prior:
        raise ValueError('incompatible checkpoint')
    records.extend((p, y) for i, (p, y) in enumerate(zip(predictions, answers)) if i != omit)
    return {'prior': prior, 'records': [[list(map(float, p)), float(y)] for p, y in records],
            'choice': decide(prior, [r[0] for r in records], [r[1] for r in records], 'confirm') if records else prior}
