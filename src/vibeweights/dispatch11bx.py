"""Single-feature-pass inference for the unchanged BW team format."""
import numpy as np

if __package__:
    from .routing11bt import _distance
    from .team11bw import Team
else:
    from routing11bt import _distance
    from team11bw import Team


class Dispatch:
    def __init__(self, record):
        team = Team(record)  # Keep a single authority for decoding and binding.
        self._hidden = team.group.base.weights[:2]
        self._readouts = [team.group.base.weights[2:]]
        self._checks = []
        for key, rule in team.rules.items():
            self._readouts.append(team.group._heads[key].expert.weights[2:])
            self._checks.append((rule.gate, rule.threshold, rule.params))

    def predict(self, x, *, next_allowed=True):
        if type(next_allowed) is not bool:
            raise ValueError('invalid fallback policy')
        x = np.asarray(x)
        if (x.ndim != 2 or x.shape[1] != 480 or x.dtype.kind not in 'iuf'
                or not np.isfinite(x).all()):
            raise ValueError('invalid acoustic input')
        best = np.zeros(len(x))
        owner = np.zeros(len(x), dtype=np.int32)
        reference_sizes = [len(x)]
        with np.errstate(over='raise', invalid='raise'):
            acoustic = x.astype(float, copy=not x.flags.c_contiguous)
            for i, (gate, threshold, params) in enumerate(self._checks, 1):
                margin = np.einsum('ij,j->i', acoustic, gate[:-1]) + gate[-1]
                reference_sizes.append(np.count_nonzero(margin > 0))
                # Strict improvement preserves BW's sorted-key tie priority.
                better = margin > best
                if not better.any():
                    continue
                if not next_allowed:
                    # Even a vetoed first choice outranks every lower margin.
                    owner[better] = 0
                    best[better] = margin[better]
                if len(params) and not x.flags.c_contiguous:
                    # BW reduces strided batches in their original order. A
                    # gathered C-order copy can flip a decision at the cutoff.
                    take = better & (_distance(x[:, -60:], params) <= threshold)
                elif len(params):
                    rows = np.flatnonzero(better)
                    take = rows[_distance(x[rows, -60:], params) <= threshold]
                else:
                    take = better & (margin > threshold)
                owner[take] = i
                if next_allowed:
                    best[take] = margin[take]

            a, b = self._hidden
            hidden = np.tanh(x.astype(np.float32, copy=False) @ a + b)
            scores = np.empty((len(x), 10), dtype=np.float32)
            for i in np.unique(owner):
                rows = np.flatnonzero(owner == i)
                w, bias = self._readouts[i]
                if len(rows) == 1 and reference_sizes[i] > 1:
                    # Avoid a GEMM -> GEMV change in BLAS summation order. BW
                    # evaluates the base on all rows, a solo on positive margins.
                    block = np.zeros((2, hidden.shape[1]), hidden.dtype)
                    block[0] = hidden[rows[0]]
                    logits = (block @ w)[:1] + bias
                else:
                    logits = hidden[rows] @ w + bias
                p = np.exp(logits - logits.max(axis=1, keepdims=True))
                scores[rows] = p / p.sum(axis=1, keepdims=True)
        return scores, owner
