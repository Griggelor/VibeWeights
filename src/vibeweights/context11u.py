"""Learn an encoding of prior observations using the later prediction loss."""
from copy import deepcopy

import numpy as np

from .neural11q import Network
from .school10 import require


class Context(Network):
    def __init__(self, base):
        super().__init__(base.n_inputs, base.n_aux, 0, base.width)
        self.step = base.step
        for name in ('params', 'm', 'v'):
            field = deepcopy(getattr(base, name))
            field['encoder'] = np.zeros((8, 8))
            setattr(self, name, field)

    def inputs(self, x, history):
        z = np.zeros(16)
        cache = None
        if history:
            a, b = map(np.concatenate, zip(*history))
            u = np.column_stack((a, np.ones(len(a))))
            hidden = np.tanh(u @ self.params['encoder'])
            signed = 2*b-1
            z = ((u+hidden).T @ signed).ravel()/len(a)
            cache = u, hidden, signed
        return np.column_stack((x, np.broadcast_to(z, (len(x), len(z))))), cache

    def _loss_and_grads(self, examples, labels, aux, strength=0.):
        x, cache = self.inputs(*examples)
        loss, grads = super()._loss_and_grads(x, labels, aux, strength)
        if cache is None:
            grads['encoder'] = np.zeros_like(self.params['encoder'])
        else:
            u, hidden, signed = cache
            # Every row shares the history. The first bias gradient already
            # sums preactivation derivatives over all rows in the new batch.
            dz = grads['b1'] @ self.params['w1'][7:].T
            dh = signed @ dz.reshape(8, 2).T / len(u)
            grads['encoder'] = u.T @ (dh*(1-hidden**2))
        return loss, grads

    def state(self):
        return dict(super().state(), version='context11u')

    @classmethod
    def restore(cls, state):
        require(state.get('version') == 'context11u', 'wrong encoder version')
        core = deepcopy(state)
        core['version'] = 1
        fields = {k: np.asarray(core[k].pop('encoder'), dtype=float) for k in ('params', 'm', 'v')}
        net = cls(Network.restore(core))
        for name, value in fields.items():
            require(value.shape == (8, 8) and np.isfinite(value).all() and
                    (name != 'v' or (value >= 0).all()), 'bad encoder')
            getattr(net, name)['encoder'] = value.copy()
        return net
