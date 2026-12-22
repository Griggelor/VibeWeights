"""A small, transparent two-hidden-layer network for synthetic PT11Q pilots.

The classifier sees both the second hidden layer and a gated projection of its
own auxiliary predictions. Auxiliary targets are used only by the training loss;
they are never inputs to inference. Masking removes the predicted bottleneck
contribution while retaining the direct hidden path. Such an ablation measures
reliance on this path, not whether an individual feature is causally necessary.

All calculations use float64 and a local seeded generator. Runs are repeatable
on a fixed NumPy/BLAS platform; floating-point reductions can differ across
platforms. This is a research baseline, not a calibrated or production model.
"""

import numpy as np


class Network:
    """Two tanh hidden layers, two independent binary logits, Adam updates."""

    def __init__(self, n_inputs, n_aux, seed, width=32):
        if any(isinstance(v, bool) or not isinstance(v, (int, np.integer)) or v <= 0
               for v in (n_inputs, n_aux, width)):
            raise ValueError("n_inputs, n_aux and width must be positive integers")
        self.n_inputs, self.n_aux, self.width = int(n_inputs), int(n_aux), int(width)
        rng = np.random.default_rng(seed)
        def weights(n_in, n_out):
            return rng.normal(0.0, np.sqrt(2.0 / (n_in + n_out)), (n_in, n_out))
        self.params = {
            'w1': weights(self.n_inputs, self.width), 'b1': np.zeros(self.width),
            'w2': weights(self.width, self.width), 'b2': np.zeros(self.width),
            'wa': weights(self.width, self.n_aux), 'ba': np.zeros(self.n_aux),
            'wc': weights(self.width, 2), 'bc': np.zeros(2),
            'wb': weights(self.n_aux, 2), 'gate': np.zeros(self.n_aux),
        }
        self.m = {k: np.zeros_like(v) for k, v in self.params.items()}
        self.v = {k: np.zeros_like(v) for k, v in self.params.items()}
        self.step = 0

    @staticmethod
    def _sigmoid(z):
        # Avoid overflow without changing the derivative in the central range.
        z = np.asarray(z, dtype=np.float64)
        out = np.empty_like(z)
        pos = z >= 0
        out[pos] = 1.0 / (1.0 + np.exp(-z[pos]))
        exp_z = np.exp(z[~pos])
        out[~pos] = exp_z / (1.0 + exp_z)
        return out

    def _inputs(self, x):
        x = np.asarray(x, dtype=np.float64)
        if x.ndim != 2 or x.shape[1] != self.n_inputs or not np.isfinite(x).all():
            raise ValueError('x must be a finite matrix with n_inputs columns')
        return x

    def _forward(self, x, mask=False):
        p = self.params
        h1 = np.tanh(x @ p['w1'] + p['b1'])
        h2 = np.tanh(h1 @ p['w2'] + p['b2'])
        a = h2 @ p['wa'] + p['ba']
        gate = self._sigmoid(p['gate'])
        logits = h2 @ p['wc'] + p['bc']
        if not mask:
            logits = logits + (a * gate) @ p['wb']
        return h1, h2, a, gate, logits

    def predict(self, x, mask=False):
        """Return N x 2 probabilities; mask removes the internal bottleneck path."""
        x = self._inputs(x)
        return self._sigmoid(self._forward(x, mask=mask)[-1])

    def auxiliary(self, x):
        """Return the model's N x n_aux internal estimates."""
        x = self._inputs(x)
        return self._forward(x)[2]

    def _loss_and_grads(self, x, labels, aux, strength=0.0):
        x = self._inputs(x)
        labels = np.asarray(labels, dtype=np.float64)
        aux = np.asarray(aux, dtype=np.float64)
        n = len(x)
        if n == 0:
            raise ValueError('training batch must not be empty')
        if labels.shape != (n, 2) or not np.isfinite(labels).all() or np.any((labels < 0) | (labels > 1)):
            raise ValueError('labels must be a finite N x 2 matrix in [0, 1]')
        if aux.shape != (n, self.n_aux) or not np.isfinite(aux).all():
            raise ValueError('aux must be a finite N x n_aux matrix')
        strength = float(strength)
        if not np.isfinite(strength) or strength < 0:
            raise ValueError('strength must be finite and nonnegative')
        p = self.params
        h1, h2, a, gate, logits = self._forward(x)
        loss = np.mean(np.logaddexp(0.0, logits) - labels * logits)
        loss += strength * np.mean((a - aux) ** 2)
        dz = (self._sigmoid(logits) - labels) / labels.size
        grads = {}
        grads['wc'] = h2.T @ dz
        grads['bc'] = dz.sum(axis=0)
        grads['wb'] = (a * gate).T @ dz
        dag = dz @ p['wb'].T
        grads['gate'] = (dag * a).sum(axis=0) * gate * (1.0 - gate)
        da = dag * gate + (2.0 * strength / aux.size) * (a - aux)
        grads['wa'] = h2.T @ da
        grads['ba'] = da.sum(axis=0)
        dh2 = dz @ p['wc'].T + da @ p['wa'].T
        dz2 = dh2 * (1.0 - h2 * h2)
        grads['w2'] = h1.T @ dz2
        grads['b2'] = dz2.sum(axis=0)
        dz1 = (dz2 @ p['w2'].T) * (1.0 - h1 * h1)
        grads['w1'] = x.T @ dz1
        grads['b1'] = dz1.sum(axis=0)
        return float(loss), grads

    def train(self, x, labels, aux, strength=0.0, lr=0.006):
        """Perform one Adam minibatch update and return its pre-update loss."""
        lr = float(lr)
        if not np.isfinite(lr) or lr <= 0:
            raise ValueError('lr must be finite and positive')
        loss, grads = self._loss_and_grads(x, labels, aux, strength)
        self.step += 1
        for key in self.params:
            self.m[key] = 0.9 * self.m[key] + 0.1 * grads[key]
            self.v[key] = 0.999 * self.v[key] + 0.001 * grads[key] ** 2
            mhat = self.m[key] / (1.0 - 0.9 ** self.step)
            vhat = self.v[key] / (1.0 - 0.999 ** self.step)
            self.params[key] -= lr * mhat / (np.sqrt(vhat) + 1e-8)
        return loss

    def state(self):
        """Return a JSON-safe, independent snapshot including Adam moments."""
        return {'version': 1, 'n_inputs': self.n_inputs, 'n_aux': self.n_aux,
                'width': self.width, 'step': self.step,
                **{name: {k: v.tolist() for k, v in getattr(self, name).items()}
                   for name in ('params', 'm', 'v')}}

    @classmethod
    def restore(cls, state):
        """Construct an independent network from a complete state snapshot."""
        if state.get('version') != 1:
            raise ValueError('unsupported checkpoint version')
        net = cls(state['n_inputs'], state['n_aux'], seed=0, width=state['width'])
        step = state['step']
        if isinstance(step, bool) or not isinstance(step, int) or step < 0:
            raise ValueError('invalid optimizer step')
        for name in ('params', 'm', 'v'):
            saved = state[name]
            current = getattr(net, name)
            if set(saved) != set(current):
                raise ValueError('invalid checkpoint parameter keys')
            for k, template in current.items():
                value = np.asarray(saved[k], dtype=np.float64)
                if value.shape != template.shape or not np.isfinite(value).all() or (name == 'v' and (value < 0).any()):
                    raise ValueError('invalid checkpoint array: ' + k)
                current[k] = value.copy()
        net.step = step
        return net
