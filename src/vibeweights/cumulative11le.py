"""JO cumulative ridge state. Sensitive model statistics, not anonymized data."""
from dataclasses import dataclass
from io import BytesIO
from hashlib import sha256

import numpy as np


def bind(count, energy, **fields):
    """Bind role, shape, dtype and track order. Detect corruption, not untrusted authors."""
    initial = np.array([count,energy],dtype='<i8').tobytes()
    h = sha256(b'vw-student-v1' + initial)
    for name,value in sorted(fields.items()):
        h.update(repr((name,value.shape,value.dtype.str)).encode('ascii'))
        h.update(value.tobytes(order='C'))
    return np.frombuffer(initial+h.digest(),dtype='<i8')


def checked(header, **fields):
    if (header.dtype!=np.dtype('<i8') or header.shape!=(6,)
            or not np.array_equal(header,bind(*header[:2].tolist(),**fields))):
        raise ValueError('invalid student track binding')
    return header[:2].tolist()


def hard_track(count, factor, values):
    hard = values[:,0]
    if (hard.min()<0 or hard.max()>1024*(count//hard.shape[1])
            or np.any(hard != np.floor(hard)) or not hard.any(axis=0).all()
            or not np.array_equal(hard.any(axis=1),factor.any(axis=0))):
        raise ValueError('invalid hard track or zero columns')


def _examples(block, size):
    if (type(block) is not np.ndarray or block.ndim != 3 or block.dtype.kind != 'i'
            or len(block) < 2 or block.shape[1] != size or not block.size
            or block.min() < 0 or block.max() > 1024 or not block.any(axis=2).all()):
        raise ValueError('invalid LE teaching block')
    return block.reshape(-1, block.shape[2]).astype(float)


def _factor(x):
    # Rotate observations to principal directions. Retain the whole Gram
    # matrix, including small directions. No threshold or rank selection.
    if len(x) > x.shape[1]:
        x = np.linalg.qr(x, mode='r')
    _, basis = np.linalg.eigh(x @ x.T)
    return basis.T @ x


@dataclass(frozen=True, slots=True)
class State:
    """F.T @ F = X.T @ X. One target moment per student, hard labels first."""
    count: int
    energy: int
    factor: np.ndarray
    moments: np.ndarray  # d x students x classes

    def __post_init__(self):
        f, b = self.factor, self.moments
        if (type(self.count) is not int or type(self.energy) is not int
                or not 0 < self.count <= self.energy < 2**53
                or any(type(a) is not np.ndarray or a.dtype != np.float64
                       or not a.size or not np.isfinite(a).all() for a in (f, b))
                or b.ndim != 3 or b.shape[2] < 2 or f.shape != (min(self.count, len(b)), len(b))
                or self.count % (2 * b.shape[2]) or self.count < 6 * b.shape[2]
                or not np.isclose(np.sum(f*f), self.energy, rtol=1e-10, atol=1e-8)
                or b.min() < 0 or b.max() > 1024 * self.count
                or not np.allclose(b.sum(axis=2), b[:, :1].sum(axis=2), rtol=1e-12, atol=1e-8)):
            raise ValueError('incompatible LE statistics')
        hard_track(self.count,f,b)
        f.setflags(write=False)
        b.setflags(write=False)

    @classmethod
    def start(cls, block, teachers):
        x = _examples(block, 6)
        c, _, d = block.shape
        if (type(teachers) is not np.ndarray or teachers.ndim != 3
                or teachers.shape[1:] != (c, d) or teachers.dtype.kind != 'i'
                or teachers.size and (teachers.min() < -32768 or teachers.max() > 32768)):
            raise ValueError('invalid LE teachers')
        # Integer dot products suffice: normalization of the input cancels
        # when the positive scores are divided by their sum.
        hard = np.eye(c).repeat(6, axis=0)
        targets = np.repeat(hard[:, None], 1+len(teachers), axis=1)
        fresh = np.arange(len(x)) % 6 >= 2
        for j, teacher in enumerate(teachers, 1):
            evidence = np.maximum(0, x[fresh] @ teacher.astype(float).T)
            mass = evidence.sum(axis=1, keepdims=True)
            soft = np.divide(evidence, mass, out=hard[fresh].copy(), where=mass > 0)
            targets[fresh, j] = (soft + hard[fresh]) / 2
        moments = (x.T @ targets.reshape(len(x), -1)).reshape(d, -1, c)
        return cls(len(x), int(np.sum(x*x)), _factor(x), moments)

    def advance(self, block):
        x = _examples(block, 2)
        d, _, c = self.moments.shape
        if block.shape != (c, 2, d):
            raise ValueError('LE class list or dimension changed')
        increment = block.sum(axis=1, dtype=np.float64).T
        return State(self.count + len(x), self.energy + int(np.sum(x*x)),
                     _factor(np.vstack((self.factor, x))), self.moments + increment[:, None, :])

    def heads(self):
        # Woodbury form: the penalty changes with the input energy at every
        # step. Never feed a quantized head into the next training update.
        f = self.factor
        d, students, c = self.moments.shape
        b = self.moments.reshape(d, -1)
        penalty = self.energy / self.count
        correction = np.linalg.solve(f @ f.T + penalty * np.eye(len(f)), f @ b)
        w = ((b - f.T @ correction) / penalty).T.reshape(students, c, d)
        # Match both JO rounding operations, including the intermediate ridge.
        q = np.rint(w * 10**9).astype(np.int64)
        norms = np.linalg.norm(q, axis=2, keepdims=True)
        return np.rint(32768 * q.astype(float) / np.where(norms > 0, norms, 1)).astype(np.int64)

    def dump(self, *, single=False):
        data = BytesIO()
        fields = dict(factor=self.factor,moments=self.moments[:, :1] if single else self.moments)
        np.savez(data,meta=bind(self.count,self.energy,**fields),**fields)
        return data.getvalue()

    @classmethod
    def load(cls, raw):
        with np.load(BytesIO(raw), allow_pickle=False) as data:
            if sorted(data.files) != ['factor', 'meta', 'moments']:
                raise ValueError('unexpected LE state members')
            fields = dict(factor=data['factor'],moments=data['moments'])
            return cls(*checked(data['meta'],**fields),**fields)


def _resume():
    import sys
    with np.load(BytesIO(sys.stdin.buffer.read()), allow_pickle=False) as data:
        if sorted(data.files) != ['lessons', 'state']:
            raise ValueError('unexpected LE continuation members')
        state = State.load(data['state'].tobytes())
        later = data['lessons']
    if (later.ndim != 3 or later.shape[1] != 20 or state.count != 6 * len(later)
            or state.moments.shape[::2] != (later.shape[2], len(later))):
        raise ValueError('unexpected LE schedule')
    history, sizes = [], []
    for t in range(11):
        if t:
            state = state.advance(later[:, 2*t-2:2*t])
        history.append(state.heads())
        sizes.append([len(state.dump(single=True)), len(state.dump()),
                      state.factor.nbytes, state.moments.nbytes, state.count])
    if any(k.startswith('vibeweights') for k in sys.modules):
        raise RuntimeError('teacher project imported by LE worker')
    out = BytesIO()
    np.savez(out, heads=np.stack(history), sizes=np.array(sizes, dtype=np.int64))
    sys.stdout.buffer.write(out.getvalue())


if __name__ == '__main__':
    _resume()
