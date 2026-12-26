"""Calibrate an incoming specialist on the recipient's own unlabelled recordings."""
import numpy as np
from .capsule11bo import import_head
from .expert11bn import Specialist
from .population11bn import Population


def protect(receiver, capsule, reserve):
    x = np.asarray(reserve)
    if (x.ndim != 2 or x.shape[1] != 480 or not len(x) or
            x.dtype.kind not in 'iuf' or not np.isfinite(x).all()):
        raise ValueError('invalid reserve')
    direct, key = import_head(receiver, capsule)
    old = receiver.predict(x)[0].argmax(1)
    changed = direct.predict(x)[0].argmax(1) != old
    count = int(changed.sum())
    if not count:
        return direct, key, count, 0.
    # Reduce only the newcomer's score. If it displaces no dissenting
    # incumbent, the decisions of all other cases remain unchanged.
    z = x[changed].astype(float)
    head = direct._heads[key]
    with np.errstate(over='raise', invalid='raise'):
        best = np.zeros(len(z))
        for member in receiver._heads.values():
            g = member.gate
            best = np.maximum(best, np.einsum('ij,j->i', z, g[:-1])+g[-1])
        gate = head.gate.copy()
        ceiling = float(np.min(best-np.einsum('ij,j->i', z, gate[:-1])))
        # Strict inequality also protects a tie after the identifier changes.
        bias = np.float32(ceiling)
        if bias >= ceiling:
            bias = np.nextafter(bias, np.float32(-np.inf))
        if not np.isfinite(bias) or bias >= gate[-1]:
            raise ValueError('no representable shift')
        shift = float(gate[-1])-float(bias)
        gate[-1] = bias
    result = Population.decode(receiver.encode())
    new_key = result.add(Specialist(head.base, head.expert, gate))
    if not np.array_equal(old, result.predict(x)[0].argmax(1)):
        raise ValueError('reserve drift')
    return result, new_key, count, shift
