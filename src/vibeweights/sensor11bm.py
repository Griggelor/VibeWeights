"""Portable weight-only transfer for AY tanh readers. No checkpoint or examples at inference."""
import hashlib
import struct
from dataclasses import dataclass

import numpy as np


_HEADER = struct.Struct("<4sBHHH")
_DIGEST = 32


def _encode(matrix, bias, bits, optimize):
    # Signed, symmetric alphabet with the all-ones symbol reserved.
    limit = (1 << (bits - 1)) - 1
    scale = np.max(np.abs(matrix), axis=0) / limit
    scale[scale == 0] = 1
    for _ in range(8 if optimize else 0):
        q = np.clip(np.rint(matrix / scale), -limit, limit)
        den = np.sum(q*q, axis=0)
        np.divide(np.sum(matrix*q, axis=0), den, out=scale, where=den > 0)
    scale = scale.astype("<f4")
    if not np.all(np.isfinite(scale) & (scale > 0)):
        raise ValueError("invalid scale")
    q = np.clip(np.rint(matrix / scale), -limit, limit)
    codes = (q + limit).astype(np.uint8).ravel()
    step = 8 // bits
    packed = np.zeros((codes.size + step - 1) // step, dtype=np.uint8)
    for i in range(step):
        part = codes[i::step]
        packed[:part.size] |= part << (i * bits)
    return scale.tobytes() + bias.astype("<f4").tobytes() + packed.tobytes()


def assimilate(weights, bits=4, *, optimize=True):
    """Compile four dense parameters (input, bias, output, bias) into VWS1 bytes."""
    if type(bits) is not int or bits not in (2, 4, 8):
        raise ValueError("expected 2, 4 or 8 bits")
    a, b, c, d = (np.asarray(w) for w in weights)
    if a.ndim != 2 or c.ndim != 2:
        raise ValueError("expected two dense matrices")
    n, h = a.shape
    m = c.shape[1]
    if (not 0 < min(n, h, m) or max(n, h, m) > 65535 or
            b.shape != (h,) or c.shape[0] != h or d.shape != (m,)):
        raise ValueError("invalid network shape")
    for w in (a, b, c, d):
        if w.dtype.kind not in "iuf" or not np.isfinite(w).all():
            raise ValueError("invalid parameters")
    with np.errstate(over="raise", invalid="raise"):
        body = _HEADER.pack(b"VWS1", bits, n, h, m)
        for w, bias in ((a, b), (c, d)):
            body += _encode(w.astype(float), bias, bits, optimize)
    return body + hashlib.sha256(body).digest()


def from_life(life):
    """Match the active Hand.read selection without carrying the retained alternative."""
    hand = life.work.hand
    active = hand.net if hand.old is None or hand.loss[0] <= hand.loss[1] else hand.old
    return {"digits": assimilate(active.w), "speech": assimilate(life.ear.w)}


@dataclass(frozen=True)
class Sensor:
    weights: tuple

    def scores(self, x):
        a, b, c, d = self.weights
        x = np.asarray(x)
        if x.ndim != 2 or x.shape[1] != len(a) or x.dtype.kind not in "iuf":
            raise ValueError("invalid input features")
        with np.errstate(over="raise", invalid="raise"):
            x = x.astype(np.float32, copy=False)
            if not np.isfinite(x).all():
                raise ValueError("nonfinite input")
            logits = np.tanh(x @ a + b) @ c + d
            p = np.exp(logits - logits.max(axis=1, keepdims=True))
            return p / p.sum(axis=1, keepdims=True)


def unpack(blob):
    """Validate before allocation. The checksum detects damage, not source identity."""
    if not isinstance(blob, bytes) or len(blob) < _HEADER.size + _DIGEST:
        raise ValueError("missing VWS1 record")
    magic, bits, n, h, m = _HEADER.unpack_from(blob)
    if magic != b"VWS1" or bits not in (2, 4, 8) or min(n, h, m) == 0:
        raise ValueError("invalid VWS1 header")
    step = 8 // bits
    expected = _HEADER.size + _DIGEST + 8*(h + m)
    expected += (n*h + step - 1)//step + (h*m + step - 1)//step
    if len(blob) != expected or hashlib.sha256(blob[:-_DIGEST]).digest() != blob[-_DIGEST:]:
        raise ValueError("damaged VWS1 record")
    pos = _HEADER.size
    weights = []
    limit = (1 << (bits - 1)) - 1
    for rows, cols in ((n, h), (h, m)):
        scale, bias = np.frombuffer(blob, "<f4", 2*cols, pos).reshape(2, cols)
        pos += 8*cols
        if not (np.isfinite(scale).all() and (scale > 0).all() and np.isfinite(bias).all()):
            raise ValueError("invalid VWS1 parameters")
        count = rows*cols
        packed = np.frombuffer(blob, np.uint8, (count + step - 1)//step, pos)
        pos += packed.size
        codes = np.empty(packed.size * step, np.uint8)
        for i in range(step):
            codes[i::step] = (packed >> (bits*i)) & ((1 << bits) - 1)
        if np.any(codes[:count] > 2*limit) or codes[count:].any():
            raise ValueError("invalid VWS1 code or padding")
        with np.errstate(over="raise"):
            matrix = (codes[:count].reshape(rows, cols).astype(np.float32) - limit) * scale
        matrix.flags.writeable = False
        weights.extend((matrix, bias.copy()))
        weights[-1].flags.writeable = False
    return Sensor(tuple(weights))
