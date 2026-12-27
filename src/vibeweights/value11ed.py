"""One-step action costs on masked DU offers and all answered anchors."""
import numpy as np

from .inquiry11dv import School, _gap, _scores
from .triad11du import Frame


ARMS = ('value', 'no_block', 'no_penalty', 'no_anchor')


def distribution(values):
    mass = np.exp(3 * (values - values.max(axis=-1, keepdims=True)))
    return mass / mass.sum(axis=-1, keepdims=True)


def costs(values, blocked, margin, penalty, replies):
    """Expected loss for unknown forms, realized loss for confirmed forms."""
    error = 1 - distribution(values).max(axis=-1)
    if replies:
        known = list(replies)
        error[..., known] = values[..., known, :].argmax(axis=-1) != list(replies.values())
    return np.where(blocked | (_gap(values) <= margin), 1., penalty * error)


class ActionSchool(School):
    def __init__(self, offers, margin=.25):
        super().__init__(offers)
        self.blocked = np.array([Frame(('One', 'Two', 'Three'), 'helps', t).blocked
                                 for t in offers])
        if not 1e-8 <= margin <= 10:
            raise ValueError('invalid margin')
        self.margin = margin

    def choose(self, replies, arm='value'):
        if arm not in ARMS:
            raise ValueError('unknown action policy')
        free, mean, covariance = self.state(replies)
        current = _scores(mean)
        future = self.forecast(free, mean, covariance)
        settings = (self.blocked & (arm != 'no_block'), self.margin,
                    1 if arm == 'no_penalty' else 5, replies)
        saved = costs(current, *settings) - costs(future, *settings)
        saved[np.arange(len(free)), :, free] = 0.
        if arm == 'no_anchor':
            saved[:, :, list(replies)] = 0.
        utility = (distribution(current[free]) * saved.sum(axis=-1)).sum(axis=-1)
        merit = utility - _gap(current[free])
        return free[int(np.argmax(np.round(merit, 12)))]
