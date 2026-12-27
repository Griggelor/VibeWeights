"""Choose a role lesson from masked offers. Only answered indices carry labels."""
import numpy as np

from .triad11du import Frame, ORDERS, design


# Each possible answer assigns one role to each of three people.
STATES = np.eye(3)[np.argsort(ORDERS, axis=1)] - 1/3


def _scores(mean):
    return mean.reshape(*mean.shape[:-2], -1, 9) @ STATES.reshape(6, 9).T


def _gap(values):
    top = np.partition(values, -2, axis=-1)
    return top[..., -1] - top[..., -2]


def _slots(indices):
    return 3*np.asarray(indices)[:, None]+np.arange(3)


class School:
    """One-step lookahead in the same centered ridge model as the reader."""

    def __init__(self, offers):
        # No person identities, predicate identities or teacher ordering metadata.
        frames = [Frame(('One', 'Two', 'Three'), 'helps', words) for words in offers]
        if len(frames) < 2 or len({f.tokens for f in frames}) != len(frames):
            raise ValueError('distinct masked offers required')
        x = design(frames)[1].reshape(3*len(frames), -1)
        self.gram = x @ x.T
        self.n = len(frames)

    def state(self, replies):
        if (type(replies) is not dict or not 0 < len(replies) < self.n
                or any(type(i) is not int or not 0 <= i < self.n
                       or type(answer) is not int or not 0 <= answer < 6
                       for i, answer in replies.items())):
            raise ValueError('invalid or exhausted lesson history')
        seen = _slots(list(replies)).ravel()
        free = [i for i in range(self.n) if i not in replies]
        k = self.gram
        projection = np.linalg.solve(k[np.ix_(seen, seen)]+2*np.eye(len(seen)), k[seen]).T
        mean = projection @ STATES[list(replies.values())].reshape(-1, 3)
        return free, mean, k-projection @ k[seen]

    @staticmethod
    def forecast(free, mean, covariance):
        # Batched Schur complement. Exact ridge refit for every candidate and
        # every possible answer, including effects on previously taught cases.
        q = _slots(free)
        c = covariance[q[:, :, None], q[:, None, :]]
        gain = covariance[:, q].transpose(1, 0, 2) @ np.linalg.inv(c+2*np.eye(3))
        delta = STATES[None]-mean[q][:, None]
        return _scores(mean[None, None]+gain[:, None] @ delta)

    def ask(self, replies, anchors, *, lookahead=True):
        if (type(anchors) is not tuple or not anchors or len(set(anchors)) != len(anchors)
                or any(type(i) is not int or i not in replies for i in anchors)):
            raise ValueError('anchors must be distinct confirmed lessons')
        free, mean, covariance = self.state(replies)
        if len(free) == 1:
            return free[0]
        current = _scores(mean)
        if not lookahead:
            merit = -_gap(current[free])
        else:
            prediction = self.forecast(free, mean, covariance)
            distribution = 3*current[free]
            weights = np.exp(distribution-distribution.max(axis=1, keepdims=True))
            weights /= weights.sum(axis=1, keepdims=True)
            # Do not reward memorising the answer just requested.
            change = np.minimum(1., _gap(prediction[:, :, free]))-np.minimum(1., _gap(current[free]))
            change *= (1.-np.eye(len(free)))[:, None, :]
            benefit = change.sum(axis=2)/(len(free)-1)
            known = prediction[:, :, list(anchors)]
            damage = np.where(_gap(known) <= .25, 1., 5.*(known.argmax(axis=3) !=
                                                        [replies[i] for i in anchors]))
            merit = (weights*(benefit-damage.mean(axis=2))).sum(axis=1)
        return free[int(np.argmax(np.round(merit, 12)))]
