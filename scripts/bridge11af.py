"""Private cross-channel replay. Project RGB measurements, never a task's answer."""
import numpy as np
from teaching11ad import initial, predict
from vibeweights.learning11ac import extend
from vibeweights.vision11af import Projector


def clips(values, rng):
    """Three synthetic color sensors. Only their signed change carries the signal."""
    mid = rng.uniform(.38, .62, (len(values), 1, 8, 8, 3))
    shift = np.clip(values, -3, 3)[:, None, None, :]*.11
    return np.stack((mid[:, 0]-shift, mid[:, 0], mid[:, 0]+shift), axis=1)


def channels(frames):
    return frames.mean(axis=(1, 2))


def replay(t, state, x, choices, y):
    """Inputs 0..6 are preserved. Recompute all old and new paths after substitution."""
    rng = np.random.default_rng([t.seed, 816])
    calibration = rng.uniform(-3, 3, (128, 3))
    projector = Projector(encoder=channels, ridge=.01).fit(clips(calibration, rng), calibration)
    frames = clips(x[:, 7:], rng)
    stats = {}
    for key, batch in [('video', frames), ('reversed', frames[:, ::-1]),
                       ('still', frames[:, 1:2])]:
        z = np.column_stack((x[:, :7], projector.transform(batch)))
        old = predict(initial(t.base, z), z, t.stock)[1]
        p = extend(z, old, state['paths'])
        stats[key] = int(((p[:, choices] >= .5) == y).sum())
    return stats
