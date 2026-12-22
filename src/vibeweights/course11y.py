"""Private course with renewable readouts. Rehearsal never writes into ancestors."""
import numpy as np
from .features11y import Library
from .neural11q import Network
from .school10 import require


def allocation(mode, j, remaining, errors, blocks=48):
    require(mode in ('early', 'cyclic', 'late', 'adaptive') and 0 <= j < blocks, 'invalid schedule')
    left = blocks-j
    require(0 <= remaining <= 4*left, 'impossible budget')
    if mode == 'adaptive':
        target = round(remaining/left)
        if len(errors) >= 2:
            delta = errors[-1] - sum(errors[:-1])/(len(errors)-1)
            target += int(delta > .04)-int(delta < -.04)
    else:
        target = 4*int({'early': j < blocks//4, 'late': j >= 3*blocks//4,
                        'cyclic': j % 4 == 3}[mode])
    return max(0, remaining-4*(left-1), min(target, remaining, 4))


class Student:
    def __init__(self, base, checkpoint=None):
        self.base = base
        if checkpoint is None:
            self.lib = Library(base)
            self.offsets = np.zeros((base.width+1, 2))
        else:
            paths, offsets = checkpoint
            self.lib = Library.restore(base, paths)
            self.offsets = np.asarray(offsets, dtype=float)
            require(self.offsets.shape == (base.width+1, len(paths)+2) and
                    np.isfinite(self.offsets).all(), 'wrong rehearsal state')

    def state(self):
        return [self.lib.state(), self.offsets.tolist()]

    def predict(self, x):
        p = self.lib.predict(x)
        h = self.lib.inputs(x)[1]
        z = np.clip(p, 1.e-10, 1-1.e-10)
        return Network._sigmoid(np.log(z/(1-z)) + h @ self.offsets)

    def offer(self, x, options):
        p = self.lib.offer(x, options)
        p[:, :self.offsets.shape[1]] = self.predict(x)
        return p

    def select(self, p, y, options):
        index, kind = self.lib.admit(p, y, options)
        if kind != 'reuse':
            self.offsets = np.pad(self.offsets, ((0, 0), (0, 1)))
        return index, kind

    def rehearse(self, x, y, index):
        h = self.lib.inputs(x)[1]
        error = self.predict(x)[:, index]-y
        self.offsets[:, index] -= .08 * (h.T @ error)/len(y)
