"""Motion measurements from a visible prefix only. All positions are in frame widths."""
import numpy as np


def energy(frames):
    f = np.asarray(frames, np.float32)
    if f.ndim != 3 or len(f) < 2 or not np.isfinite(f).all() or f.min() < 0 or f.max() > 255:
        raise ValueError('expected multiple 8-bit grey frames')
    return np.maximum(np.abs(np.diff(f, axis=0))-12., 0.)


def center(maps):
    mass = maps.sum(axis=1)
    w = mass.shape[-1]
    return (mass @ ((np.arange(w)+.5)/w)+.5)/(mass.sum(-1)+1)


def position(frames):
    return float(center(energy(frames).sum(0, keepdims=True))[0])


def grid(m, h=6, w=8):
    return m.reshape(h, m.shape[0]//h, w, m.shape[1]//w).mean(axis=(1,3)).ravel()


def feature(frames):
    """Fixed-length movement profile plus statistics of the location of change."""
    f = np.asarray(frames, np.float32)
    e = energy(f)
    if f.shape[1:] != (48, 64) or len(f) < 12:
        raise ValueError('need at least twelve 48 by 64 frames')
    maps = np.stack([part.sum(0) for part in np.array_split(e, 4)])
    x = center(maps)
    y = center(maps.transpose(0,2,1))
    sx = np.polyfit(np.arange(4), x, 1)[0]
    dx = x[-1]-x[0]
    dy = y[-1]-y[0]
    q = e.mean(axis=(1,2))
    loc = np.array([x[-1], dx, sx, x[-1]-x[-2], x[-2]-x[-3], x.std(), dy, y.mean()])
    still = (f[len(f)//2]-f[len(f)//2].mean()) / (10+f[len(f)//2].std())
    motion = e.mean(0)
    # A translated, size-normalised motion map complements the absolute map.
    cx, cy = int(round(64*x.mean())), int(round(48*y.mean()))
    aligned = np.roll(motion, (24-cy, 32-cx), axis=(0, 1))
    profile = motion.sum(1)
    parts = [grid(np.sqrt(motion)), grid(np.sqrt(aligned)), np.sqrt(profile/64),
             np.array([q.mean(), q.std(), abs(sx)*40, abs(dx)*10, x.std()*20, y.std()*20]),
             grid(still)]
    return np.concatenate(parts), loc, grid(still)


class Readout:
    """A private regularised, nonlinear readout on the pupil's observations."""
    def fit(self, x, y):
        x = np.asarray(x, dtype=float)
        self.mean = x.mean(0)
        self.scale = np.maximum(1e-5, x.std(0))
        self.base = self._normalize(x)
        kernel = self._kernel(self.base)
        self.offset = np.mean(y, axis=0)
        self.w = np.linalg.solve(kernel+.08*np.eye(len(x)), y-self.offset)
        return self

    def _normalize(self, x):
        return np.clip((x-self.mean)/self.scale, -5, 5)/np.sqrt(len(self.mean))

    def _kernel(self, z):
        dot = z @ self.base.T
        d2 = (z*z).sum(1)[:,None]+(self.base*self.base).sum(1)-2*dot
        return np.exp(-.6*np.maximum(d2, 0))+.3*dot

    def scores(self, x):
        return self._kernel(self._normalize(np.asarray(x))) @ self.w+self.offset


class Motion:
    def fit(self, observations, labels, future):
        vector, loc, still = map(np.stack, zip(*observations))
        self.action = Readout().fit(vector, labels)
        self.still = Readout().fit(still, labels)
        self.delta = Readout().fit(loc, np.asarray(future)-loc[:, 0])
        return self

    def predict(self, observations):
        vector, loc, still = map(np.stack, zip(*observations))
        return (self.action.scores(vector), self.still.scores(still),
                np.clip(loc[:, 0]+self.delta.scores(loc), 0, 1), loc[:, 0])
