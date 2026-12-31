"""Lossless column storage for sensitive LE statistics. Laboratory data only."""
from dataclasses import dataclass
from hashlib import sha256
from io import BytesIO

import numpy as np

if __package__:
    from .cumulative11le import State, bind, checked
else:
    # The isolated continuation only imports NumPy and the adjacent LE module.
    from pathlib import Path
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from cumulative11le import State, bind, checked


def occupied(state):
    used = state.factor.any(axis=0)
    if (not (state.moments.any(axis=2) == used[:, None]).all()
            or np.signbit(state.factor[:, ~used]).any()
            or np.signbit(state.moments[~used]).any()):
        raise ValueError('inconsistent LE zero columns')
    return used


@dataclass(frozen=True)
class Compact:
    count: int
    energy: int
    mask: np.ndarray
    factor: np.ndarray
    moments: np.ndarray

    @classmethod
    def from_state(cls, state):
        mask = occupied(state)
        return cls(state.count, state.energy, mask, state.factor[:, mask].copy(),
                   state.moments[mask].copy())

    def expand(self):
        # LE uses min(number of examples, original width), irrespective of
        # the occupied width. Never form a truncated low-rank approximation.
        width = len(self.mask)
        size = int(self.mask.sum())
        if (self.mask.dtype != np.bool_ or self.mask.ndim != 1 or size < 1
                or self.factor.dtype != np.float64 or self.moments.dtype != np.float64
                or self.factor.shape != (min(self.count, width), size)
                or self.moments.ndim != 3 or len(self.moments) != size):
            raise ValueError('invalid LH dimensions')
        factor = np.zeros((len(self.factor), width))
        moments = np.zeros((width, *self.moments.shape[1:]))
        factor[:, self.mask] = self.factor
        moments[self.mask] = self.moments
        state = State(self.count, self.energy, factor, moments)
        if not np.array_equal(occupied(state), self.mask):
            raise ValueError('redundant LH column')
        return state

    def advance(self, lesson):
        updated = Compact.from_state(self.expand().advance(lesson))
        if (self.mask & ~updated.mask).any():
            raise ArithmeticError('lost LE feature')
        return updated

    def withdraw(self):
        """Keep only the hard target track. Do not retain a view of soft moments."""
        return Compact(self.count, self.energy, self.mask.copy(), self.factor.copy(),
                       self.moments[:, :1].copy())


def dump(value, *, compressed=True):
    """Same NumPy archive and DEFLATE settings with and without column removal."""
    fields = dict(factor=value.factor, moments=value.moments)
    if isinstance(value, Compact):
        fields['layout'] = np.array([1, len(value.mask)], dtype='<i8')
        fields['mask'] = np.packbits(value.mask)
    data = BytesIO()
    (np.savez_compressed if compressed else np.savez)(data, meta=bind(value.count,value.energy,**fields), **fields)
    return data.getvalue()


def load(raw):
    """Restore a compact LH packet. Plain dense NPZ controls use State.load."""
    with np.load(BytesIO(raw), allow_pickle=False) as data:
        if sorted(data.files) != ['factor', 'layout', 'mask', 'meta', 'moments']:
            raise ValueError('unexpected LH packet members')
        meta, layout = data['meta'], data['layout']
        if (layout.dtype != np.dtype('<i8') or layout.shape != (2,)):
            raise ValueError('invalid LH header')
        factor, moments, mask = data['factor'], data['moments'], data['mask']
        count, energy = checked(meta,layout=layout,mask=mask,factor=factor,moments=moments)
        version, width = layout.tolist()
        if version != 1 or min(count, width) < 1:
            raise ValueError('invalid LH layout')
        packed = mask
        if packed.dtype != np.uint8 or packed.shape != ((width+7)//8,):
            raise ValueError('invalid LH mask')
        bits = np.unpackbits(packed)
        if bits[width:].any():
            raise ValueError('nonzero LH padding')
        result = Compact(count, energy, bits[:width].astype(bool), factor, moments)
    result.expand()
    return result


def _resume():
    import sys
    import json
    with np.load(BytesIO(sys.stdin.buffer.read()), allow_pickle=False) as data:
        if sorted(data.files) != ['lessons', 'packet']:
            raise ValueError('unexpected LH continuation members')
        active = load(data['packet'].tobytes())
        later = data['lessons']
    if (later.ndim != 3 or later.shape[1] != 20 or active.count != 6 * len(later)
            or len(active.mask) != later.shape[2] or active.moments.shape[2] != len(later)):
        raise ValueError('unexpected LH schedule')
    hard = active.withdraw()
    rows = []
    for t in range(11):
        if t:
            lesson = later[:, 2*t-2:2*t]
            active = active.advance(lesson)
            hard = hard.advance(lesson)
        if t == 5:
            active, hard = load(dump(active)), load(dump(hard))
        all_state, clean = active.expand(), hard.expand()
        if clean.dump() != all_state.dump(single=True):
            raise ArithmeticError('independent LH withdrawal differs')
        rows.append([sha256(all_state.dump()).hexdigest(),
                     sha256(all_state.heads().astype('<i4').tobytes()).hexdigest(),
                     sha256(clean.heads().astype('<i4').tobytes()).hexdigest()])
    if any(k.startswith('vibeweights') for k in sys.modules):
        raise RuntimeError('teacher project imported by LH worker')
    print(json.dumps(rows))


if __name__ == '__main__':
    _resume()
