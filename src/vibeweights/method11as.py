"""Learn a reusable sequence of attention over supplied transition operators.

Each example supplies its own row-stochastic operators: the learned parameters
refer to slots, not the numerical values or names of those operators.
"""
import json
import numpy as np


def _ops(value, slots=None):
    a = np.asarray(value, dtype=float)
    if (a.ndim != 3 or a.shape[0] == 0 or a.shape[1] == 0 or
            a.shape[1] != a.shape[2] or (slots is not None and a.shape[0] != slots) or
            not np.isfinite(a).all() or np.any(a < 0) or
            not np.allclose(a.sum(axis=2), 1, atol=1e-7, rtol=0)):
        raise ValueError('ops must be row-stochastic with shape (slots, states, states)')
    return a


def _index(value, n):
    if isinstance(value, (bool, np.bool_)) or not isinstance(value, (int, np.integer)) or not 0 <= value < n:
        raise ValueError('state must be an integer within the operator alphabet')
    return int(value)


def _softmax(z):
    e = np.exp(z - z.max(axis=1, keepdims=True))
    return e / e.sum(axis=1, keepdims=True)


class Method:
    """Learn slot compositions by likelihood, with bounded adaptive depth.

    ``max_depth`` and ``restarts`` bound search effort; neither the path nor its
    length is supplied. The search is non-convex and does not guarantee recovery.
    """
    def __init__(self, seed=0, max_depth=8, restarts=5):
        if not isinstance(max_depth, int) or max_depth < 1 or not isinstance(restarts, int) or restarts < 1:
            raise ValueError('max_depth and restarts must be positive integers')
        self.seed, self.max_depth, self.restarts = seed, max_depth, restarts
        self.weights_ = None

    def fit(self, examples):
        examples = list(examples)
        if not examples:
            raise ValueError('at least one example is required')
        arrays, xs, ys = [], [], []
        for ops, x, y in examples:
            a = _ops(ops, arrays[0].shape[0] if arrays else None)
            if arrays and a.shape != arrays[0].shape:
                raise ValueError('training examples must share operator shape')
            arrays.append(a)
            xs.append(_index(x, a.shape[1]))
            ys.append(_index(y, a.shape[1]))
        a = np.stack(arrays)
        b, slots, n, _ = a.shape
        a = np.concatenate((a, np.broadcast_to(np.eye(n), (b, 1, n, n))), axis=1)
        xs, ys = np.array(xs), np.array(ys)
        initial = np.eye(n)[xs]
        rng = np.random.default_rng(self.seed)
        best_loss, best_weights = float('inf'), None
        # Shorter depths are preferred if they explain the observations.
        for depth in range(1, self.max_depth + 1):
            for restart in range(self.restarts):
                logits = rng.normal(0, .35, (depth, slots + 1))
                m = np.zeros_like(logits)
                v = np.zeros_like(logits)
                best_local, stale = float('inf'), 0
                for step in range(1, 251):
                    weights = _softmax(logits)
                    states = [initial]
                    matrices = []
                    for w in weights:
                        mat = np.einsum('s,bsij->bij', w, a, optimize=True)
                        matrices.append(mat)
                        states.append(np.einsum('bi,bij->bj', states[-1], mat))
                    prob = np.maximum(states[-1][np.arange(b), ys], 1e-12)
                    loss = -np.log(prob).mean()
                    if loss < best_loss:
                        best_loss, best_weights = loss, logits.copy()
                    # Validate a discretized candidate against every observation.
                    if step % 10 == 0 or step == 1:
                        choices = weights.argmax(axis=1)
                        hard = initial.copy()
                        for choice in choices:
                            hard = np.einsum('bi,bij->bj', hard, a[:, choice])
                        hard_loss = -np.log(np.maximum(hard[np.arange(b), ys], 1e-12)).mean()
                        if hard_loss < 1e-8:
                            self.weights_ = np.full((depth, slots + 1), -16.0)
                            self.weights_[np.arange(depth), choices] = 16.0
                            return self
                    if loss < best_local - 1e-6:
                        best_local, stale = loss, 0
                    else:
                        stale += 1
                    if stale >= 45:
                        break
                    grad_state = np.zeros((b, n))
                    grad_state[np.arange(b), ys] = -1 / (b * prob)
                    grad = np.empty_like(logits)
                    for t in range(depth - 1, -1, -1):
                        values = np.einsum('bi,bsij,bj->s', states[t], a, grad_state, optimize=True)
                        grad[t] = weights[t] * (values - weights[t] @ values)
                        grad_state = np.einsum('bij,bj->bi', matrices[t], grad_state)
                    m = .9 * m + .1 * grad
                    v = .999 * v + .001 * grad * grad
                    logits -= .12 * (m / (1 - .9 ** step)) / (np.sqrt(v / (1 - .999 ** step)) + 1e-8)
        self.weights_ = best_weights
        return self

    def distribution(self, ops, x):
        if self.weights_ is None:
            raise ValueError('method must be fitted first')
        a = _ops(ops, self.weights_.shape[1] - 1)
        x = _index(x, a.shape[1])
        state = np.eye(a.shape[1])[x]
        a = np.concatenate((a, np.eye(a.shape[1])[None]), axis=0)
        for w in _softmax(self.weights_):
            state = state @ np.einsum('s,sij->ij', w, a)
        return state

    def path(self):
        if self.weights_ is None:
            raise ValueError('method must be fitted first')
        identity = self.weights_.shape[1] - 1
        return tuple(int(i) for i in self.weights_.argmax(axis=1) if i != identity)

    def save(self):
        """Return JSON containing only learned attention logits."""
        if self.weights_ is None:
            raise ValueError('method must be fitted first')
        return json.dumps({'weights': self.weights_.tolist()})

    @classmethod
    def load(cls, payload):
        try:
            data = json.loads(payload)
            weights = np.asarray(data['weights'], dtype=float)
            if weights.ndim != 2 or weights.shape[0] < 1 or weights.shape[1] < 2 or not np.isfinite(weights).all():
                raise ValueError
        except (TypeError, ValueError, KeyError) as exc:
            raise ValueError('invalid method weights') from exc
        obj = cls()
        obj.weights_ = weights.copy()
        return obj
