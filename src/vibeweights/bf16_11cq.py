"""One local U17D routed expert or its core's universal SwiGLU, without MLX."""
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
import struct

import numpy as np


U17D_SHA256 = '2854d33dbec4b6898a5b40feb20fd1bfd9db7b4bc876a4ed64b4219de0748b76'
U17D_BYTES = 5_923_195_400
_HIDDEN = 2048
# Source digest, compressed layer, local expert (-1 for universal), D, C.
_HEADER = struct.Struct('<4s32sBhHH')


def _selection(layer, expert):
    if type(layer) is not int or not 0 <= layer < 36:
        raise ValueError('expected compressed layer 0..35')
    if expert is not None and (type(expert) is not int or not 0 <= expert < 256):
        raise ValueError('expected a local expert index or None')


def _encode(matrix, shape):
    if matrix.shape != shape or matrix.dtype != np.float32 or not np.isfinite(matrix).all():
        raise ValueError('invalid decoded expert matrix')
    bits = np.ascontiguousarray(matrix).view(np.uint32)
    if np.any(bits & 65535):
        raise ValueError('weights are not exact BF16 values')
    return (bits >> 16).astype('<u2').tobytes()


def _decode(data):
    return (np.frombuffer(data, '<u2').astype(np.uint32) << 16).view(np.float32)


@dataclass(frozen=True)
class _Expert:
    """Immutable BF16 weights in gate, up, down order. Compute in float32."""
    layer: int
    expert: int | None
    channels: int
    _data: bytes

    def __post_init__(self):
        _selection(self.layer, self.expert)
        if (type(self.channels) is not int or not 1 <= self.channels <= 65535
                or type(self._data) is not bytes
                or len(self._data) != 6 * self.channels * _HIDDEN
                or not np.isfinite(_decode(self._data)).all()):
            raise ValueError('invalid BF16 payload')

    def pack(self):
        return _HEADER.pack(b'CQ01', bytes.fromhex(U17D_SHA256), self.layer,
                            -1 if self.expert is None else self.expert,
                            _HIDDEN, self.channels) + self._data

    def __call__(self, x):
        x = np.asarray(x)
        if (x.ndim not in (1, 2) or not x.size or x.shape[-1] != _HIDDEN
                or x.dtype.kind not in 'fiu' or not np.isfinite(x).all()):
            raise ValueError('expected finite [D] or [N,D] input')
        gate, up, down = _decode(self._data).reshape(3, -1)
        shape = self.channels, _HIDDEN
        with np.errstate(over='raise', invalid='raise', under='ignore'):
            x = x.astype(np.float32, copy=False)
            g = x @ gate.reshape(shape).T
            u = x @ up.reshape(shape).T
            # Stable sigmoid also for large negative preactivations.
            a = np.exp(-np.abs(g))
            h = g * (np.where(g < 0, a, 1.0) / (1.0 + a)) * u
            y = h @ down.reshape(_HIDDEN, self.channels).T
        if not np.isfinite(y).all():
            raise FloatingPointError('nonfinite expert output')
        return y


def restore(blob, expected_sha256):
    """Use a digest recorded at import, independently of the stored blob."""
    if (type(blob) is not bytes or len(blob) < _HEADER.size
            or sha256(blob).hexdigest() != expected_sha256):
        raise ValueError('expert checksum mismatch')
    tag, source, layer, local, hidden, channels = _HEADER.unpack_from(blob)
    if tag != b'CQ01' or source.hex() != U17D_SHA256 or hidden != _HIDDEN:
        raise ValueError('wrong expert format or donor')
    return _Expert(layer, None if local == -1 else local, channels, blob[_HEADER.size:])


def _extract(reader, layer, expert):
    prefix = f'core_ops.L{layer:02d}.'
    names = ('sh_gate', 'sh_up', 'sh_down') if expert is None else ('gate_up', 'down')
    keys = [prefix + name for name in names]
    if any(reader.dtype(k) != 'BF16' for k in keys):
        raise ValueError('expected BF16 expert weights')
    shapes = [tuple(reader.shape(k)) for k in keys]
    d = _HIDDEN
    if expert is None:
        c, _ = shapes[0]
        if shapes != [(c, d), (c, d), (d, c)] or not 0 < c <= 65535:
            raise ValueError('invalid universal branch shape')
        gate, up, down = (reader[k] for k in keys)
    else:
        n, width, _ = shapes[0]
        c = width // 2
        if (shapes != [(n, 2*c, d), (n, d, c)] or not 0 < c <= 512
                or not expert < n <= 256):
            raise ValueError('invalid expert bank or local expert index')
        gu, down = (reader.slice(k, expert) for k in keys)
        gate, up = np.split(gu, 2, axis=0)
    data = _encode(gate, (c, d)) + _encode(up, (c, d)) + _encode(down, (d, c))
    return _Expert(layer, expert, c, data)


def load_u17d_expert(path, layer=0, expert=0):
    """Pin the complete checkpoint before reading just one branch into memory."""
    _selection(layer, expert)
    path = Path(path)
    if path.stat().st_size != U17D_BYTES:
        raise ValueError('wrong U17D checkpoint size')
    from .tensor11cn import SafeTensorSet
    with SafeTensorSet([path], expected={path: U17D_SHA256}) as reader:
        return _extract(reader, layer, expert)
