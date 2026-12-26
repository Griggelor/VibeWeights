"""PT11BY readout changes bound to a pre-existing BW solo and detector."""
from hashlib import sha256
import numpy as np

from .capsule11bo import export_head
from .expert11bn import Specialist
from .population11bn import Population
from .routing11bt import MODES, Router, bind
from .sensor11bm import Sensor


def _hidden(model, audio):
    x = np.asarray(audio)
    if (x.ndim != 2 or x.shape[1] != 480 or not len(x) or x.dtype.kind not in 'iuf'
            or not np.isfinite(x).all()):
        raise ValueError('invalid observations')
    a, b = model.weights[:2]
    with np.errstate(over='raise', invalid='raise'):
        return np.tanh(x.astype(np.float32) @ a + b).astype(float)


def _change(first, second):
    if any(not np.array_equal(a, b) for a, b in zip(first.weights[:2], second.weights[:2])):
        raise ValueError('changed hidden representation')
    delta = second.weights[2].astype(float) - first.weights[2]
    return delta - delta.mean(axis=1, keepdims=True)


def rank(first, second, trace=None, *, mode='combined'):
    """No labels or evaluation data. Break equal saliences by original row number."""
    strength = np.square(_change(first, second)).sum(axis=1)
    if mode == 'strength':
        score = strength
    elif mode in ('combined', 'activity'):
        activity = np.square(_hidden(first, trace)).mean(axis=0)
        score = activity if mode == 'activity' else activity * strength
    else:
        raise ValueError('unknown ranking method')
    return np.argsort(-score, kind='stable')


def _reader(model, detector):
    if type(detector) is not bytes:
        raise ValueError('expected bound detector')
    route = Router(model, detector)
    return route.pop._heads[route.pop.keys[0]]


def _quantize(delta):
    peak = np.max(np.abs(delta))
    with np.errstate(over='raise', invalid='raise'):
        scale = np.asarray(peak / 7 if peak else 1., '<f4')
        if scale <= 0:
            raise ValueError('unrepresentable scale')
        codes = (np.clip(np.rint(delta / scale), -7, 7) + 7).astype(np.uint8).ravel()
    return scale.tobytes() + (codes[::2] | (codes[1::2] << 4)).tobytes()


def pack(old, detector, new, updated, *, rows=None, int4=False, reconstruct=None):
    """Emit new FP32 rows or a dense signed four-bit delta, plus full new bias."""
    first = _reader(old, detector)
    second = _reader(new, updated)
    if (first.gate.tobytes() != second.gate.tobytes() or detector[:-32] != updated[:-32]
            or Population(first.base).encode() != Population(second.base).encode()):
        raise ValueError('changed basis, gate or detector')
    if type(int4) is not bool or (int4 and rows is not None) or (rows is None and reconstruct is not None):
        raise ValueError('ambiguous encoding')
    w, b = second.expert.weights[2:]
    if int4:
        count = 0
        data = _quantize(w.astype(float) - first.expert.weights[2])
    elif rows is None:
        count = 80
        data = w.astype('<f4').tobytes()
    else:
        ids = np.asarray(rows)
        if (ids.ndim != 1 or ids.dtype.kind not in 'iu' or len(ids) not in (10, 20, 40)
                or np.any(ids >= 80) or np.any(ids < 0) or len(np.unique(ids)) != len(ids)):
            raise ValueError('invalid rows')
        ids = np.sort(ids)
        count = len(ids)
        selected = w[ids]
        if reconstruct is not None:
            h = _hidden(first.expert, reconstruct)
            target = h @ _change(first.expert, second.expert)
            delta = np.linalg.lstsq(h[:, ids], target, rcond=None)[0]
            selected = first.expert.weights[2][ids] + delta
        with np.errstate(over='raise', invalid='raise'):
            data = ids.astype(np.uint8).tobytes() + selected.astype('<f4').tobytes()
    body = b'VWCY' + bytes([count]) + sha256(old + detector).digest() + b.astype('<f4').tobytes() + data
    return body + sha256(body).digest()


def apply(old, detector, packet):
    """Rebuild the VWH1/VWT1 offer solely from the recipient state and packet."""
    first = _reader(old, detector)
    if (type(packet) is not bytes or len(packet) < 109 or packet[:4] != b'VWCY'
            or packet[5:37] != sha256(old + detector).digest()
            or packet[-32:] != sha256(packet[:-32]).digest()):
        raise ValueError('damaged or stale update')
    count, data = packet[4], packet[77:-32]
    sizes = {0: 404, 10: 410, 20: 820, 40: 1640, 80: 3200}
    if sizes.get(count) != len(data):
        raise ValueError('invalid update size')
    w = first.expert.weights[2].copy()
    if count == 0:
        scale = float(np.frombuffer(data[:4], '<f4')[0])
        packed = np.frombuffer(data[4:], np.uint8)
        codes = np.column_stack((packed & 15, packed >> 4)).reshape(80, 10)
        if not np.isfinite(scale) or scale <= 0 or np.any(codes == 15):
            raise ValueError('invalid quantized change')
        with np.errstate(over='raise', invalid='raise'):
            w[:] = w + (codes.astype(float) - 7) * scale
    elif count == 80:
        w[:] = np.frombuffer(data, '<f4').reshape(80, 10)
    else:
        ids = np.frombuffer(data[:count], np.uint8)
        if ids[-1] >= 80 or np.any(ids[1:] <= ids[:-1]):
            raise ValueError('invalid row order')
        w[ids] = np.frombuffer(data[count:], '<f4').reshape(count, 10)
    bias = np.frombuffer(packet[37:77], '<f4')
    model = Sensor((*first.base.weights[:2], w, bias))
    group = Population(first.base)
    key = group.add(Specialist(first.base, model, first.gate))
    if group.encode() == old:
        raise ValueError('unchanged offer')
    rebound = bind(MODES[detector[4]], group.encode(), detector[5:-32])
    return export_head(group, key), rebound
