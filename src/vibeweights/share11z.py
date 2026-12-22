"""Private routing repair trained solely on visible, labelled guard pairs."""
import numpy as np


def cue_features(cue):
    x, y = cue
    # Order-independent cue statistics; labels are already supplied with each cue.
    return np.concatenate((np.mean(x, axis=0), np.mean(y, axis=0),
                           np.mean(x[:, :, None] * y[:, None, :], axis=0).ravel()))


def pair_success(model, x, y):
    bits = ((model.predict(x) >= .5) == y).all(axis=1)
    if len(bits) % 2:
        raise ValueError('guards must contain complete pairs')
    return bits.reshape(-1, 2).all(axis=1)


def train_router(pool, records, ridge=1.):
    """Fit per-expert pair success from cues; never observe evaluation outcomes.

    Pool and guard labels are private training inputs. The returned arrays own
    their storage, and inference requires only a cue and these parameters.
    """
    if not pool or not records or ridge <= 0:
        raise ValueError('router needs experts, records and positive regularization')
    x = np.stack([cue_features(r['cue']) for r in records])
    targets = np.array([[pair_success(m, *r['rare']).mean() for m in pool]
                        for r in records])
    mean, scale = x.mean(axis=0), x.std(axis=0)
    scale = np.where(scale < 1e-8, 1., scale)
    z = (x - mean) / scale
    # Centering the target leaves its intercept unpenalized.
    intercept = targets.mean(axis=0)
    weights = np.linalg.solve(z.T @ z + ridge * np.eye(z.shape[1]),
                              z.T @ (targets - intercept))
    return dict(mean=mean.copy(), scale=scale.copy(), weights=weights.copy(),
                intercept=intercept.copy(), examples=sum(len(r['rare'][0]) for r in records))


def route(router, cue):
    z = (cue_features(cue) - router['mean']) / router['scale']
    return int(np.argmax(router['intercept'] + z @ router['weights']))


def router_bytes(router):
    return sum(v.nbytes for v in router.values() if isinstance(v, np.ndarray))
