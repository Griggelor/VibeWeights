"""Opt-in numerical experts for the Environment. No admission or publication."""
from collections.abc import Mapping
from dataclasses import asdict, dataclass
from types import MappingProxyType

import numpy as np

from .environment import Environment, Signal, identifier
from .relay11br import apply

WIDTH = 2048
INPUT = 'cp.state'


def _states(x):
    if (type(x) is not np.ndarray or x.dtype != np.float32 or x.ndim != 2
            or not len(x) or x.shape[1] != WIDTH or not np.isfinite(x).all()):
        raise ValueError('expected nonempty finite FP32 states of width 2048')
    return x


def _head(params):
    if not isinstance(params, (tuple, list)) or len(params) != 2:
        raise ValueError('need weight matrix and bias')
    w, b = params
    if (any(type(a) is not np.ndarray or a.dtype not in (np.float32, np.float64)
            or not np.isfinite(a).all() for a in (w, b))
            or b.ndim != 1 or not 1 <= b.size <= 4096 or w.shape != (WIDTH, b.size)):
        raise ValueError('incompatible private readout')
    # Break aliases to live learners, including views into mutable model state.
    return tuple(np.frombuffer(a.tobytes(), a.dtype).reshape(a.shape) for a in (w, b))


@dataclass(frozen=True)
class Work:
    kernel_calls: int
    kernel_rows: int
    head_rows: int


class Expert:
    """One trusted, row-local native kernel and one or more private affine heads.

    Request topics are cp.ask.<name> with value (1,). Emit cp.out.<name> only in
    the configured scope. No hidden state is shared across calls or scopes.
    """
    def __init__(self, instance, kernel, heads, *, scope='lab'):
        self.id = identifier(instance)
        self.scope = identifier(scope)
        if not callable(kernel) or not isinstance(heads, Mapping) or not heads:
            raise ValueError('kernel and readouts required')
        self.kernel = kernel
        for name in heads:
            identifier('cp.expert.' + identifier(name))
        self.heads = MappingProxyType({k: _head(heads[k]) for k in sorted(heads)})

    def evaluate(self, x, requests, *, dense=False):
        """Return compact requested rows in input order. Unrequested heads are absent."""
        _states(x)
        if (type(dense) is not bool or not isinstance(requests, Mapping) or requests.keys() != self.heads.keys() or any(
                type(mask) is not np.ndarray or mask.dtype != np.bool_ or mask.shape != (len(x),)
                for mask in requests.values())):
            raise ValueError('need one boolean mask per readout')
        active = np.ones(len(x), bool) if dense else np.logical_or.reduce(list(requests.values()))
        if not active.any():
            return {}, Work(0, 0, 0)
        with np.errstate(over='raise', invalid='raise', divide='raise'):
            # Boolean indexing protects the caller even for in-place kernels.
            states = _states(self.kernel(x[active]))
            if len(states) != active.sum():
                raise ValueError('kernel changed row count')
            scores = {}
            for name, head in self.heads.items():
                selected = requests[name][active]
                if selected.any():
                    y = apply(head, states[selected])
                    if not np.isfinite(y).all():
                        raise ValueError('nonfinite readout')
                    scores[name] = y
        return scores, Work(1, len(states), sum(map(len, scores.values())))

    def _pending(self, snapshot):
        facts = {s.topic: s.values for s in snapshot if s.scope == self.scope}
        names = [name for name in self.heads if facts.get('cp.ask.' + name) == (1,)
                 and 'cp.out.' + name not in facts]
        return facts.get(INPUT), names

    def relevant(self, snapshot):
        values, names = self._pending(snapshot)
        return values is not None and bool(names)

    def forward(self, snapshot):
        values, names = self._pending(snapshot)
        if values is None or not names:
            return ()
        with np.errstate(over='raise', invalid='raise'):
            x = np.asarray([values], dtype=np.float32)
        result, _ = self.evaluate(x, {k: np.array([k in names]) for k in self.heads})
        return tuple(Signal(self.scope, 'cp.out.' + k, tuple(v[0].tolist()))
                     for k, v in result.items())


def probes():
    """Fixed local projections for wiring checks only. No semantic labels."""
    rng = np.random.default_rng(1103)
    return {k: ((rng.standard_normal((WIDTH, n)) / np.sqrt(WIDTH)).astype(np.float32),
                np.zeros(n, dtype=np.float32)) for k, n in [('left', 2), ('right', 3)]}


def compare(kernel, x, heads=None, requests=None):
    """Same readouts, requests and kernel object. Count actual work, not elapsed time."""
    _states(x)
    shared = Expert('cp.shared', kernel, probes() if heads is None else heads)
    if requests is None:
        # First row all, then one per head, then none. Repeat without padding.
        phase = np.arange(len(x)) % (len(shared.heads) + 2)
        requests = {k: (phase == 0) | (phase == i) for i, k in enumerate(shared.heads, 1)}
    together, shared_work = shared.evaluate(x, requests)
    dense, dense_work = shared.evaluate(x, requests, dense=True)
    alone, work = {}, []
    for k, params in shared.heads.items():
        specialist = Expert('cp.expert.' + k, kernel, {k: params})
        y, used = specialist.evaluate(x, {k: requests[k]})
        alone.update(y)
        work.append(used)
    if together.keys() != alone.keys() or together.keys() != dense.keys():
        raise ValueError('different head coverage')
    baseline, _ = Expert('cp.identity', lambda a: a, shared.heads).evaluate(x, requests)

    def delta(other):
        return max((float(np.max(np.abs(v.astype(float) - other[k])))
                    for k, v in together.items()), default=None)

    def flips(other):
        return sum(int(np.count_nonzero(v.argmax(1) != other[k].argmax(1)))
                   for k, v in together.items())

    separate = Work(sum(w.kernel_calls for w in work), sum(w.kernel_rows for w in work),
                    sum(w.head_rows for w in work))
    return dict(rows=len(x), requested={k: int(mask.sum()) for k, mask in requests.items()},
                separate=asdict(separate), dense_shared=asdict(dense_work),
                max_abs_vs_dense=delta(dense), argmax_differences_vs_dense=flips(dense),
                shared=asdict(shared_work), max_abs_difference=delta(alone),
                argmax_differences=flips(alone), max_abs_vs_identity=delta(baseline),
                argmax_changes_vs_identity=flips(baseline))


def verify_environment(kernel, row, expected):
    """Run one two-head request through the real proposal and validation loop.

    The caller provides an independently calculated post-kernel state. Keep
    reference results solely in the host validators, outside the expert snapshot.
    """
    x, ref = (_states(np.asarray(a)[None, :])[0] for a in (row, expected))
    heads = probes()
    inputs = [Signal('lab', INPUT, tuple(x.tolist()))]
    targets = {}
    for k, (w, bias) in heads.items():
        inputs.append(Signal('lab', 'cp.ask.' + k, (1,)))
        targets['lab', 'cp.out.' + k] = ref.astype(float) @ w + bias
    goal = ('lab', 'cp.out.left')

    def check(experts):
        errors = []

        def validator(target):
            def accept(snapshot, values):
                if len(values) != len(target):
                    return False
                errors.append(float(np.max(np.abs(target - values))))
                return bool(np.allclose(target, values, atol=2e-5, rtol=2e-5))
            return accept

        validators = {key: validator(target) for key, target in targets.items()}
        result = Environment(experts, validators).run(inputs, goal)
        published = {(s['scope'], s['topic']) for s in result['facts']}
        complete = targets.keys() <= published
        if (result['faults'] or (experts and (result['status'] != 'OK' or not complete))
                or (not experts and (result['status'] != 'STAGNATION' or result['hypotheses']))):
            raise ValueError('Environment did not verify expected proposals or ablation')
        return dict(status=result['status'], steps=result['steps'],
                    published=len(published.intersection(targets)), max_error=max(errors, default=None))

    return dict(separate=check([Expert('cp.expert.' + k, kernel, {k: v}) for k, v in heads.items()]),
                shared=check([Expert('cp.shared', kernel, heads)]), removed=check([]))


def fold(heads, left, right, scale=-0.5):
    """Absorb x + scale*(x @ left) @ right into each affine readout.

    No 2048-square intermediate or dependency on the factors in the result.
    Only exact for a linear residual directly before the heads.
    """
    if (not isinstance(heads, Mapping) or not heads
            or type(scale) not in (int, float) or not np.isfinite(scale)
            or any(type(a) is not np.ndarray or a.ndim != 2 or a.dtype not in (np.float32, np.float64)
                   or not np.isfinite(a).all() for a in (left, right))
            or left.shape[0] != WIDTH or not left.shape[1] or right.shape != left.T.shape):
        raise ValueError('incompatible linear residual')
    a, b = left.astype(float), right.astype(float)
    result = {}
    with np.errstate(over='raise', invalid='raise'):
        for name, head in heads.items():
            w, bias = _head(head)
            revised = w.astype(float) + scale * (a @ (b @ w))
            result[identifier(name)] = _head((revised, bias.astype(float)))
    return result
