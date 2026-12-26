"""Small affine and low-rank nonlinear relays for the AY laboratory."""
import numpy as np


def affine(x, y):
    """Ridge with unpenalized intercept. Solve on the smaller side."""
    if (x.ndim != 2 or y.ndim != 2 or len(x) != len(y) or len(x) < 2 or
            not np.isfinite(x).all() or not np.isfinite(y).all()):
        raise ValueError('invalid paired states')
    mx, my = x.mean(0), y.mean(0)
    a, b = x-mx, y-my
    if len(a) < a.shape[1]:
        w = a.T @ np.linalg.solve(a @ a.T + 10*np.eye(len(a)), b)
    else:
        w = np.linalg.solve(a.T @ a + 10*np.eye(a.shape[1]), a.T @ b)
    return w, my - mx @ w


def folded(x, hidden, output):
    w, b = affine(x, hidden)
    c, d = output
    return w @ c, b @ c + d


def compress(x, states, output):
    if states.shape != (len(x), 80) or len(x) < 17 or not np.isfinite(states).all():
        raise ValueError('invalid anchor states')
    center = states.mean(0)
    z = states - center
    basis = np.linalg.svd(z, full_matrices=False)[2][:16]
    w, b = affine(x, z @ basis.T)
    return w, b, basis, center, output[0].copy(), output[1].copy()


def apply(params, x):
    if len(params) == 2:
        return x @ params[0] + params[1]
    w, b, basis, center, c, d = params
    return np.tanh((x @ w + b) @ basis + center) @ c + d


def predict(base, gate, params, x):
    """Evaluate the specialist only where the independent gate opened."""
    if (x.ndim != 2 or x.shape[1] != 480 or not np.isfinite(x).all() or
            any(not np.isfinite(p).all() for p in (*base, *gate, *params))):
        raise ValueError('nonfinite or invalid input')
    result = apply(base, x)
    active = np.zeros(len(x), dtype=bool)
    if params:
        active = apply(gate, x).ravel() > 0
        result[active] = apply(params, x[active])
    if not np.isfinite(result).all():
        raise ValueError('invalid scores')
    return result, active


if __name__ == '__main__':
    # Isolated reader receives a fixed set of plain numeric arrays, never a learner.
    import sys
    with np.load(sys.argv[1], allow_pickle=False) as data:
        base = data['w'], data['b']
        gate = data['g'], data['offset']
        test = data['x']
        out = {}
        for name in ('base', 'labels', 'local200', 'logits', 'soft', 'linear', 'relay', 'swap', 'uninformed'):
            count = 0 if name == 'base' else 6 if name in ('relay', 'swap', 'uninformed') else 2
            weights = tuple(data[name+str(i)] for i in range(count))
            out[name], out[name+'_gate'] = predict(base, gate, weights, test)
    np.savez(sys.argv[2], **out)
