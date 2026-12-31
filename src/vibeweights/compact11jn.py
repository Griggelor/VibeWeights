"""Portable fixed-width rows and certified pair decisions. No training imports."""
from hashlib import sha256
from math import gcd
from struct import Struct
import sys

import numpy as np

_HEADER = Struct('<4sBH')
_ROW = Struct('<Bq')


def checked(bank):
    if (type(bank) is not np.ndarray or bank.ndim != 2 or bank.dtype.kind != 'i'
            or len(bank) not in (10, 45) or not 2 <= bank.shape[1] <= 1025
            or int(bank.min()) <= -2**63):
        raise ValueError('invalid signed bank')
    return bank.astype(np.int64, copy=False)


def width(row):
    return 1 + max(int(row.max()), ~int(row.min())).bit_length()


def pack(bank):
    rows = checked(bank)
    body = bytearray(_HEADER.pack(b'JN01', len(rows), rows.shape[1]-1))
    for row in rows.tolist():
        data, bias = row[:-1], row[-1]
        bits = 1 + max(max(data), ~min(data)).bit_length()
        mask = (1 << bits)-1
        word = 0
        for v in reversed(data):
            word = (word << bits) | (v & mask)
        body += _ROW.pack(bits, bias)
        body += word.to_bytes((bits*len(data)+7)//8, 'little')
    return bytes(body) + sha256(body).digest()


def unpack(packet):
    if (type(packet) is not bytes or len(packet) < _HEADER.size+32
            or sha256(packet[:-32]).digest() != packet[-32:]):
        raise ValueError('damaged compact bank')
    name, n, dim = _HEADER.unpack_from(packet)
    if name != b'JN01' or n not in (10, 45) or not 1 <= dim <= 1024:
        raise ValueError('invalid header')
    offset, end = _HEADER.size, len(packet)-32
    result = np.empty((n, dim+1), dtype=np.int64)
    for row in result:
        if offset + _ROW.size > end:
            raise ValueError('short header')
        bits, row[-1] = _ROW.unpack_from(packet, offset)
        offset += _ROW.size
        length = (bits*dim+7)//8
        if not 1 <= bits <= 64 or offset+length > end:
            raise ValueError('bad width or length')
        word = int.from_bytes(packet[offset:offset+length], 'little')
        offset += length
        sign, mask = 1 << (bits-1), (1 << bits)-1
        for i in range(dim):
            row[i] = ((word & mask) ^ sign) - sign
            word >>= bits
        if word or bits != width(row[:-1]):
            raise ValueError('noncanonical row')
    if offset != end:
        raise ValueError('trailing bytes')
    return checked(result)


def reduce_votes(bank):
    """For integer z and g>0, g*z+b >= 0 iff z + floor(b/g) >= 0."""
    rows = checked(bank)
    if len(rows) != 45:
        raise ValueError('only binary signs are preserved')
    divisor = [gcd(*row) or 1 for row in rows[:, :-1].tolist()]
    return rows // np.array(divisor, dtype=np.int64)[:, None]


def inputs(images, bank):
    rows = checked(bank)
    if (type(images) is not np.ndarray or images.ndim != 2 or not images.size
            or images.dtype.kind not in 'iu' or images.shape[1] != rows.shape[1]-1
            or images.min() < 0 or images.max() > 255):
        raise ValueError('invalid image batch')
    x = images.astype(np.int64, copy=False)
    peak = int(x.max())
    limit = max(abs(row[-1]) + peak*sum(map(abs, row[:-1])) for row in rows.tolist())
    if limit >= 2**63:
        raise ArithmeticError('unsafe signed score')
    return x, rows, limit


def direct(images, bank):
    x, w, limit = inputs(images, bank)
    # Every partial sum is exact in binary64 under this bound.
    if limit < 2**53:
        return (x.astype(float) @ w[:, :-1].astype(float).T + w[:, -1]).astype(np.int64)
    return x @ w[:, :-1].T + w[:, -1]


def selective(images, bank):
    """Return exact negative signs, midpoint guesses, and the actual refinement mask."""
    x, rows, bound = inputs(images, bank)
    if len(rows) != 45:
        raise ValueError('pair bank required')
    scales = [1 << max(0, width(row)-8) for row in rows[:, :-1]]
    if bound + (max(scales)-1)*int(x.sum(axis=1).max()) >= 2**63:
        raise ArithmeticError('unsafe interval')
    step = np.asarray(scales, dtype=np.int64)
    coarse = (rows[:, :-1] // step[:, None]).astype(np.int8)
    base = (x.astype(float) @ coarse.astype(float).T).astype(np.int64)
    lower = base * step + rows[:, -1]
    uncertainty = x.sum(axis=1)[:, None]*(step-1)
    upper = lower + uncertainty
    refine = (lower < 0) & (upper >= 0)
    negative = upper < 0
    i, j = np.nonzero(refine)
    for start in range(0, len(i), 4096):
        selected, pair = i[start:start+4096], j[start:start+4096]
        exact = np.einsum('ij,ij->i', x[selected], rows[pair, :-1]) + rows[pair, -1]
        negative[selected, pair] = exact < 0
    return negative, lower + uncertainty//2 < 0, refine


if __name__ == '__main__':
    data = np.load('exam.npy', allow_pickle=False)
    for i in range(int(sys.argv[1])):
        size = int.from_bytes(sys.stdin.buffer.read(4), 'little')
        if not 0 < size < 400000:
            raise ValueError('frame size')
        bank = unpack(sys.stdin.buffer.read(size))
        if len(bank) == 10:
            sys.stdout.buffer.write(direct(data, bank).astype('<i8').tobytes())
        else:
            sys.stdout.buffer.write(np.asarray(selective(data, bank), dtype='u1').tobytes())
    if sys.stdin.buffer.read(1) or any(m.startswith('vibeweights') for m in sys.modules):
        raise ValueError('invalid isolated replay')
