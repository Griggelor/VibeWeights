"""Trainable input projection for the PT11Q synthetic neural baseline.

The full seven-dimensional matrix starts near identity and sees only numeric
inputs. Its rows and columns have no assigned meanings. Matching-label pairs
may be regularized during training only; inference requires no labels. The
pair coefficient multiplies the mean squared difference across matching pairs
and coordinates. Differences in NumPy/BLAS can change floating-point results
across platforms, despite deterministic local initialization and float64.
"""
import numpy as np

from .neural11q import Network


class Model(Network):
    def __init__(self, seed, learn=True, width=32):
        if not isinstance(learn, (bool, np.bool_)):
            raise ValueError('learn must be a boolean')
        super().__init__(7, 2, seed, width=width)
        self.learn = bool(learn)
        rng = np.random.default_rng(seed)
        self.params['projection'] = np.eye(7) + rng.normal(0., .01, (7, 7))
        self.m['projection'] = np.zeros((7, 7))
        self.v['projection'] = np.zeros((7, 7))

    def project(self, x, bypass=False):
        x = self._inputs(x)
        return x @ self.params['projection'] if self.learn and not bypass else x.copy()

    def _forward(self, x, mask=False, bypass=False):
        return super()._forward(self.project(x, bypass=bypass), mask=mask)

    def predict(self, x, mask=False, bypass=False):
        return self._sigmoid(self._forward(x, mask=mask, bypass=bypass)[-1])

    def hidden(self, x):
        h1, h2, _, _, _ = self._forward(x)
        return h1, h2

    def auxiliary(self, x):
        return self._forward(x)[2]

    def _loss_and_grads(self, x, labels, aux, strength=0., pair=0.):
        x = self._inputs(x)
        labels = np.asarray(labels, dtype=np.float64)
        aux = np.asarray(aux, dtype=np.float64)
        n = len(x)
        if n == 0:
            raise ValueError('training batch must not be empty')
        if labels.shape != (n, 2) or not np.isfinite(labels).all() or np.any((labels < 0) | (labels > 1)):
            raise ValueError('labels must be a finite N x 2 matrix in [0, 1]')
        if aux.shape != (n, 2) or not np.isfinite(aux).all():
            raise ValueError('aux must be a finite N x 2 matrix')
        strength, pair = float(strength), float(pair)
        if not np.isfinite(strength) or strength < 0 or not np.isfinite(pair) or pair < 0:
            raise ValueError('loss strengths must be finite and nonnegative')
        if pair and n % 2:
            raise ValueError('pair loss requires an even batch size')
        p = self.params
        z = self.project(x)
        h1, h2, a, gate, logits = super()._forward(z)
        loss = np.mean(np.logaddexp(0., logits) - labels * logits)
        loss += strength * np.mean((a - aux) ** 2)
        dz = (self._sigmoid(logits) - labels) / labels.size
        grads = {'wc': h2.T @ dz, 'bc': dz.sum(axis=0),
                 'wb': (a * gate).T @ dz}
        dag = dz @ p['wb'].T
        grads['gate'] = (dag * a).sum(axis=0) * gate * (1. - gate)
        da = dag * gate + (2. * strength / aux.size) * (a - aux)
        grads['wa'] = h2.T @ da
        grads['ba'] = da.sum(axis=0)
        dh2 = dz @ p['wc'].T + da @ p['wa'].T
        dz2 = dh2 * (1. - h2*h2)
        grads['w2'] = h1.T @ dz2
        grads['b2'] = dz2.sum(axis=0)
        dz1 = (dz2 @ p['w2'].T) * (1. - h1*h1)
        grads['w1'] = z.T @ dz1
        grads['b1'] = dz1.sum(axis=0)
        dzproj = dz1 @ p['w1'].T
        if pair:
            matches = np.all(labels[0::2] == labels[1::2], axis=1)
            if matches.any():
                delta = z[0::2][matches] - z[1::2][matches]
                loss += pair * np.mean(delta ** 2)
                d = 2. * pair * delta / delta.size
                indexes = np.flatnonzero(matches) * 2
                dzproj[indexes] += d
                dzproj[indexes + 1] -= d
        grads['projection'] = x.T @ dzproj if self.learn else np.zeros_like(p['projection'])
        return float(loss), grads

    def train(self, x, labels, aux, strength=0., pair=0., lr=.004):
        lr = float(lr)
        if not np.isfinite(lr) or lr <= 0:
            raise ValueError('lr must be finite and positive')
        loss, grads = self._loss_and_grads(x, labels, aux, strength, pair)
        self.step += 1
        for key in self.params:
            if key == 'projection' and not self.learn:
                continue
            self.m[key] = .9*self.m[key] + .1*grads[key]
            self.v[key] = .999*self.v[key] + .001*grads[key]**2
            mhat = self.m[key] / (1. - .9**self.step)
            vhat = self.v[key] / (1. - .999**self.step)
            self.params[key] -= lr * mhat / (np.sqrt(vhat) + 1e-8)
        return loss

    def state(self):
        state = super().state()
        state.update(version='pt11r-v1', learn=self.learn)
        return state

    @classmethod
    def restore(cls, state):
        if state.get('version') != 'pt11r-v1' or state.get('n_inputs') != 7 or state.get('n_aux') != 2:
            raise ValueError('invalid checkpoint version or dimensions')
        net = cls(seed=0, learn=state['learn'], width=state['width'])
        step = state['step']
        if isinstance(step, bool) or not isinstance(step, int) or step < 0:
            raise ValueError('invalid optimizer step')
        for name in ('params', 'm', 'v'):
            current, saved = getattr(net, name), state[name]
            if set(current) != set(saved):
                raise ValueError('invalid checkpoint parameter keys')
            for k, template in current.items():
                value = np.asarray(saved[k], dtype=np.float64)
                if value.shape != template.shape or not np.isfinite(value).all() or (name == 'v' and (value < 0).any()):
                    raise ValueError('invalid checkpoint array: ' + k)
                current[k] = value.copy()
        net.step = step
        return net
