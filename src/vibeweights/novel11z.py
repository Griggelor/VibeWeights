"""Private feature comparisons and evidence-selected anonymous feature scopes.

Each model consumes the same rows and labels. Scope selection uses validation
examples only; candidate subsets are generic coordinate masks, not law names.
"""
import itertools
import numpy as np

MODES = ('old', 'raw', 'bridge', 'neurons')


def design(old, raw, mode, mask=(0, 1)):
    old, raw = np.asarray(old, float), np.asarray(raw, float)
    if old.ndim != 2 or raw.ndim != 2 or len(old) != len(raw):
        raise ValueError('incompatible features')
    if mode not in MODES or len(set(mask)) != len(mask) or any(i < 0 or i >= raw.shape[1] for i in mask):
        raise ValueError('invalid mode or mask')
    extra = raw[:, list(mask)]
    return old if mode == 'old' else extra if mode == 'raw' else np.column_stack((old, extra))


def fit(x, y, seed, nonlinear=False, steps=240, state=None):
    """Deterministic full-batch gradient descent; state includes all parameters."""
    x, y = np.asarray(x, float), np.asarray(y, float).reshape(-1)
    if (x.ndim != 2 or len(x) != len(y) or not len(x) or not np.isfinite(x).all()
            or not np.isin(y, [0, 1]).all() or steps < 0):
        raise ValueError('invalid training data')
    if state is None:
        rng = np.random.default_rng(seed)
        center, scale = x.mean(axis=0), np.maximum(x.std(axis=0), 1e-6)
        d = x.shape[1]
        state = dict(center=center.tolist(), scale=scale.tolist(), step=0,
                     w=(rng.normal(0, .1, (d, 12)) if nonlinear else np.zeros((d, 1))).tolist(),
                     b=np.zeros(12 if nonlinear else 1).tolist(),
                     v=(rng.normal(0, .1, 12) if nonlinear else np.zeros(0)).tolist(), c=0., nonlinear=nonlinear)
    if state['nonlinear'] != nonlinear or not 0 <= state['step'] <= steps:
        raise ValueError('incompatible training state')
    s = dict(state)
    center, scale = np.asarray(s['center']), np.asarray(s['scale'])
    z = (x-center)/scale
    w, b, v, c = np.asarray(s['w'], float), np.asarray(s['b'], float), np.asarray(s['v'], float), float(s['c'])
    for _ in range(s['step'], steps):
        h = np.tanh(z @ w+b) if nonlinear else z @ w+b
        logits = h @ v+c if nonlinear else h[:, 0]
        p = 1/(1+np.exp(-np.clip(logits, -40, 40)))
        e = (p-y)/len(y)
        if nonlinear:
            dh = e[:, None]*v*(1-h*h)
            v -= .15*(h.T @ e)
            c -= .15*e.sum()
        else:
            dh = e[:, None]
        w -= .15*(z.T @ dh)
        b -= .15*dh.sum(axis=0)
    return dict(center=center.tolist(), scale=scale.tolist(), step=steps, w=w.tolist(), b=b.tolist(), v=v.tolist(), c=c, nonlinear=nonlinear)


def predict(state, x):
    z = (np.asarray(x, float)-state['center'])/state['scale']
    h = z @ np.asarray(state['w']) + state['b']
    logits = np.tanh(h) @ state['v'] + state['c'] if state['nonlinear'] else h[:, 0]
    return 1/(1+np.exp(-np.clip(logits, -40, 40)))


def select_scope(old, raw, y, validation, seed, steps=240, nonlinear=False):
    """Fit every coordinate subset and select by validation log loss."""
    vo, vr, vy = validation
    masks = [m for n in range(raw.shape[1]+1) for m in itertools.combinations(range(raw.shape[1]), n)]
    choices = []
    for mask in masks:
        model = fit(design(old, raw, 'bridge', mask), y, seed, nonlinear=nonlinear, steps=steps)
        p = np.clip(predict(model, design(vo, vr, 'bridge', mask)), 1e-9, 1-1e-9)
        loss = float(-np.mean(vy*np.log(p)+(1-vy)*np.log(1-p)))
        choices.append((loss, len(mask), mask, model))
    loss, _, mask, model = min(choices, key=lambda a: (a[0], a[1], a[2]))
    return mask, model, loss
