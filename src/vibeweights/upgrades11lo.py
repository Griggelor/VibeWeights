"""PT11LO. Reversible additive LG upgrades within one declared feature/class space.

The ledger is local laboratory state. Origin and space are trusted experiment
labels. A forwarded copy must keep its original origin and version. A detached
LG student can learn and predict without the ledger, but cannot revoke just one
source. Earlier exports remain usable and track differences disclose impulses.
"""
from dataclasses import dataclass, field, replace
from math import fsum

import numpy as np

from . import prior11lg as lg


def _label(value):
    if type(value) is not str or not value or value != value.strip():
        raise ValueError('invalid origin or space')


def _revision(origin, version):
    _label(origin)
    if type(version) is not int or version < 1:
        raise ValueError('invalid revision')


@dataclass(frozen=True, slots=True, init=False)
class Upgrade:
    """One complete LG impulse. Keep an immutable copy, including its shape."""
    origin: str
    version: int
    _shape: tuple
    _data: bytes = field(repr=False)

    def __init__(self, origin, version, delta):
        _revision(origin, version)
        if (type(delta) is not np.ndarray or delta.ndim != 2 or not delta.size
                or delta.shape[1] < 2 or delta.dtype != np.float64
                or not np.isfinite(delta).all()):
            raise ValueError('invalid LG impulse')
        # LG fits six examples per class. For penalty p, the largest
        # singular gain of the ridge map is 1/(2 sqrt(p)). LG multiplies
        # by p/2 and each label has norm sqrt(6). p <= 1024**2 * D.
        bound = 256 * np.sqrt(6 * len(delta)) * (1 + 1e-10)
        if np.max(np.abs(delta)) > bound or np.max(np.linalg.norm(delta, axis=0)) > bound:
            raise ValueError('outside LG impulse range')
        values = delta.copy()
        values[values == 0] = 0.0  # Canonicalize signed zeros in unassigned columns.
        object.__setattr__(self, 'origin', origin)
        object.__setattr__(self, 'version', version)
        object.__setattr__(self, '_shape', values.shape)
        object.__setattr__(self, '_data', values.tobytes())

    @property
    def delta(self):
        return np.frombuffer(self._data, dtype=np.float64).reshape(self._shape)


@dataclass(frozen=True, slots=True, eq=False)
class Ledger:
    """Immutable revisions over a hard-only LG history. Start with Ledger.start."""
    _local: lg.Student = field(repr=False)
    space: str
    active: tuple[Upgrade, ...] = ()
    _revoked: tuple[tuple[str, int], ...] = ()

    def __post_init__(self):
        _label(self.space)
        if (type(self._local) is not lg.Student or self._local.signed.shape[1] != 1
                or type(self.active) is not tuple or type(self._revoked) is not tuple):
            raise ValueError('expected an independent local track and fixed inventory')
        # A caller owning LG arrays can re-enable writes. Revalidate and detach.
        object.__setattr__(self, '_local', self._local.withdraw())
        shape = self._local.signed.shape[::2]
        if any(type(u) is not Upgrade or u._shape != shape for u in self.active):
            raise ValueError('incompatible impulse')
        names = [u.origin for u in self.active]
        retired = []
        for record in self._revoked:
            if type(record) is not tuple or len(record) != 2:
                raise ValueError('invalid revoked revision')
            _revision(*record)
            retired.append(record[0])
        if (names != sorted(set(names)) or retired != sorted(set(retired))
                or set(names).intersection(retired)):
            raise ValueError('ambiguous origin or order')

    @classmethod
    def start(cls, block, space):
        lg.le._examples(block, 6)
        c, _, d = block.shape
        return cls(lg.Student.start(block, np.zeros((d, 1, c))), space)

    @property
    def local(self):
        """Detach even the factor so consumers cannot change older snapshots."""
        return self._local.withdraw()

    def advance(self, block):
        return replace(self, _local=self._local.advance(block))

    def apply(self, upgrade, space):
        """Install one complete revision, never an increment to an older version."""
        _label(space)
        if space != self.space or type(upgrade) is not Upgrade:
            raise ValueError('incompatible space or upgrade')
        active = {u.origin: u for u in self.active}
        revoked = dict(self._revoked)
        key = upgrade.origin
        previous = active.get(key)
        if previous == upgrade:
            return self
        last = previous.version if previous else revoked.get(key, 0)
        if upgrade.version <= last:
            raise ValueError('stale, revoked or conflicting revision')
        active[key] = upgrade
        revoked.pop(key, None)
        return replace(self, active=tuple(active[k] for k in sorted(active)),
                       _revoked=tuple(sorted(revoked.items())))

    def revoke(self, origin):
        """Forget the payload, retaining a version floor to reject delayed copies."""
        _label(origin)
        revoked = dict(self._revoked)
        if origin in revoked:
            return self
        active = {u.origin: u for u in self.active}
        if origin not in active:
            raise ValueError('unknown origin')
        revoked[origin] = active.pop(origin).version
        return replace(self, active=tuple(active.values()), _revoked=tuple(sorted(revoked.items())))

    def student(self):
        """Rebuild from the hard track. Equal whole impulses have one vote.

        Distinct overlapping impulses add. If another origin supplies an exact
        copy, it remains effective until the last such origin has been removed.
        """
        local = self._local
        hard = local.signed[:, 0]
        unique = tuple({u._data: u.delta for u in self.active}.values())
        if len(unique) <= 2:
            total = sum(unique, np.zeros_like(hard))
        else:
            terms = (v.flat for v in unique)
            total = np.fromiter(map(fsum, zip(*terms, strict=True)), dtype=np.float64,
                                count=hard.size).reshape(hard.shape)
        combined = hard + total
        signed = np.stack((hard, combined), axis=1)
        return lg.Student(local.count, local.energy, local.factor.copy(), signed)
