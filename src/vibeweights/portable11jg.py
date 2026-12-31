"""Portable integer classifier. No training code, source identities or images."""
from hashlib import sha256
from struct import Struct
import sys

import numpy as np

_HEADER = Struct('<4sHH')
_TASK = Struct('<BH')
_KIND = (b'JG1Q', b'JG1A', b'JG1D')  # question, answer, deployment


def valid_tasks(tasks):
    if (type(tasks) is not tuple or len(tasks) > 45
            or any(type(t) is not tuple or len(t) != 2 for t in tasks)
            or any(type(k) is not int or type(m) is not int or not 0 <= k < 10
                   or not 0 < m < 1024 or m & (1 << k) for k, m in tasks)
            or len(set(tasks)) != len(tasks)):
        raise ValueError('invalid specialist tasks')
    return tasks


def encode(kind, dim, tasks, weights=None):
    """Fixed-width little-endian wire format. Digest detects accidental changes."""
    valid_tasks(tasks)
    if (type(dim) is not int or not 1 <= dim <= 1024 or kind not in _KIND
            or (not tasks and kind != b'JG1D')):
        raise ValueError('invalid packet')
    body = _HEADER.pack(kind, dim, len(tasks)) + b''.join(_TASK.pack(*t) for t in tasks)
    if kind == b'JG1Q':
        if weights is not None:
            raise ValueError('unexpected weights')
    else:
        n = len(tasks) + (10 if kind == b'JG1D' else 0)
        if (not isinstance(weights, np.ndarray) or weights.dtype.kind not in 'iu'
                or weights.shape != (n, dim+1) or weights.min() < -(2**31)
                or weights.max() >= 2**31):
            raise ValueError('invalid weight bank')
        body += weights.astype('<i4').tobytes()
    return body + sha256(body).digest()


def decode(packet, kind):
    if (type(packet) is not bytes or len(packet) < _HEADER.size + 32
            or sha256(packet[:-32]).digest() != packet[-32:]):
        raise ValueError('damaged packet')
    tag, d, n = _HEADER.unpack_from(packet)
    if tag != kind or kind not in _KIND or n > 45 or not 1 <= d <= 1024:
        raise ValueError('incompatible packet')
    start = _HEADER.size + n * _TASK.size
    rows = 0 if kind == b'JG1Q' else n + (10 if kind == b'JG1D' else 0)
    if len(packet) != start + rows * (d+1)*4 + 32 or (not n and kind != b'JG1D'):
        raise ValueError('packet length')
    tasks = valid_tasks(tuple(_TASK.iter_unpack(packet[_HEADER.size:start])))
    weights = None
    if rows:
        weights = np.frombuffer(packet[start:-32], '<i4').reshape(rows, d+1).astype(np.int64)
    return d, tasks, weights


def pixels(x):
    if (not isinstance(x, np.ndarray) or x.ndim != 2 or not x.size
            or x.dtype.kind not in 'iu' or x.min() < 0 or x.max() > 255
            or x.shape[1] > 1024):
        raise ValueError('invalid images')
    return x.astype(np.int64, copy=False)


def apply(packet, images):
    """Return local winner, runner-up, consulted rows, votes to switch, decision."""
    d, tasks, bank = decode(packet, b'JG1D')
    x = pixels(images)
    if x.shape[1] != d:
        raise ValueError('wrong image dimensions')
    # 1024 * 255 * 2**31 + 2**31 < 2**50 throughout the accepted domain.
    # Binary64 BLAS is exact in this range, including every partial sum.
    values = x.astype(np.float64) @ bank[:, :-1].T + bank[:, -1]
    first, second = np.argsort(-values[:, :10], kind='stable', axis=1)[:, :2].T
    used = np.zeros(len(x), dtype=int)
    switch = used.copy()
    for (a, mask), v in zip(tasks, values[:, 10:].T, strict=True):
        forward = (first == a) & ((mask >> second) & 1 == 1)
        reverse = (second == a) & ((mask >> first) & 1 == 1)
        used += forward | reverse
        switch += (forward & (v < 0)) | (reverse & (v >= 0))
    return np.column_stack((first, second, used, switch,
                            np.where(switch*2 > used, second, first))).astype(np.uint8)


if __name__ == '__main__':
    # One fresh interpreter per school. Frames contain only deployment weights.
    data = np.load('exam.npy', allow_pickle=False)
    for count in range(int(sys.argv[1])):
        size = int.from_bytes(sys.stdin.buffer.read(4), 'little')
        if not 0 < size < 230_000:
            raise ValueError('bad frame')
        sys.stdout.buffer.write(apply(sys.stdin.buffer.read(size), data).tobytes())
    if sys.stdin.buffer.read(1) or any(m.startswith('vibeweights') for m in sys.modules):
        raise RuntimeError('trailing input or project loaded')
