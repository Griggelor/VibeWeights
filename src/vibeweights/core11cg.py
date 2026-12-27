"""PT11CG inference and fixed-format weights. No teacher, training or task oracle."""
from hashlib import sha256
import json
from math import prod
from pathlib import Path
import sys
from time import process_time_ns

import numpy as np

# Index by recipient symbol to obtain the corresponding CB symbol.
POSITION = np.array([2, 0, 3, 1])
SWITCH = np.array([1, 0])
FACTS = ((64, 24), (24,), (24, 4), (4,))
CORE = ((6, 64), (64,), (64, 4), (4,))
SOURCE = ((54, 64), *CORE[1:])
KERNEL = b'CGK1'
MODEL = b'CGM1'


def weights(arrays, shapes):
    parts = []
    for a, shape in zip(arrays, shapes, strict=True):
        if a.shape != shape or a.dtype != np.float64 or not np.isfinite(a).all():
            raise ValueError('incompatible weights')
        parts.append(a.astype('<f8', copy=False).tobytes())
    return b''.join(parts)


def _seal(tag, source, data):
    body = tag + bytes.fromhex(source) + data
    return body + sha256(body).digest()


def _read(blob, tag, shapes, source):
    size = 68 + 8 * sum(map(prod, shapes))
    if (len(blob) != size or blob[:4] != tag or blob[4:36].hex() != source
            or sha256(blob[:-32]).digest() != blob[-32:]):
        raise ValueError('wrong format, source or checksum')
    offset = 36
    arrays = []
    for shape in shapes:
        a = np.frombuffer(blob, '<f8', prod(shape), offset).reshape(shape)
        if not np.isfinite(a).all():
            raise ValueError('nonfinite weights')
        arrays.append(a)
        offset += a.nbytes
    return tuple(arrays)


def extract(donor, source):
    """Prune CB object rows, fuse the known symbol alignment into input and output."""
    if sha256(weights(donor, SOURCE)).hexdigest() != source:
        raise ValueError('CB source differs from reference, check NumPy and BLAS')
    a, b, w, d = donor
    core = (a[np.r_[48 + POSITION, 52 + SWITCH]], b, w[:, POSITION], d[POSITION])
    return _seal(KERNEL, source, weights(core, CORE))


def assimilate(facts, kernel, source, expected_kernel):
    """Bind the recipient's unchanged private classifier to a pinned transfer."""
    if sha256(kernel).hexdigest() != expected_kernel:
        raise ValueError('unexpected kernel')
    core = _read(kernel, KERNEL, CORE, source)
    return _seal(MODEL, source, weights(facts, FACTS) + weights(core, CORE))


def load(blob, source):
    params = _read(blob, MODEL, FACTS + CORE, source)
    return params[:4], params[4:]


def recall(facts):
    """One-hot object lookup followed by the learned hidden and output layers."""
    a, b, w, d = facts
    scores = np.tanh(a + b) @ w + d
    return scores[:32].argmax(1), scores[32:, :2].argmax(1)


def transition(core, state, op):
    a, b, w, d = core
    return (np.tanh(a[state] + a[4 + op] + b) @ w + d).argmax(1)


def follow(known, vehicles, routes, step):
    """Fixed routing and recurrence. No external correction or implicit lookup table."""
    positions, switches = known
    vehicles, routes = np.asarray(vehicles), np.asarray(routes)
    if (vehicles.ndim != 1 or routes.ndim != 2 or len(vehicles) != len(routes)
            or any(a.dtype.kind not in 'iu' or not a.size or a.min() < 0 or a.max() >= 32
                   for a in (vehicles, routes))):
        raise ValueError('invalid vehicle or route')
    state = positions[vehicles]
    trace = np.empty(routes.shape, dtype=np.int8)
    for i, ids in enumerate(routes.T):
        state = step(state, switches[ids])
        trace[:, i] = state
    return trace


def predict(blob, source, vehicles, routes):
    facts, core = load(blob, source)
    return follow(recall(facts), vehicles, routes, lambda s, op: transition(core, s, op))


if __name__ == '__main__':
    # Isolated runner. Only receives the combined weights and public query IDs.
    data = Path(sys.argv[1]).read_bytes()
    source_id = sys.argv[2]
    queries = json.load(sys.stdin)
    private, transplanted = load(data, source_id)
    known = recall(private)
    outputs = []
    for vehicles, routes in queries:
        start = process_time_ns()
        trace = follow(known, vehicles, routes, lambda s, op: transition(transplanted, s, op))
        outputs.append([process_time_ns() - start, trace.tolist()])
    json.dump(dict(facts=[v.tolist() for v in known], outputs=outputs,
                   sha256=sha256(data).hexdigest()), sys.stdout)
