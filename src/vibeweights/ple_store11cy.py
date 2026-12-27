"""Bounded row import from R2 5b39047f897f55256877fd3b2c8127516fe4d198.

The checkpoint uses 128 logical tables in three physical files. Read offsets
from the verified tensor header, never from filenames or manifest offsets.
"""
from pathlib import Path

import numpy as np

from .tensor11cn import SafeTensorSet


SHARDS = {
    'ple-00001-of-00003.safetensors': 'c19f5655e06bee243de23030b0323ebaa13c164cea9fbc441e287810ce56331c',
    'ple-00002-of-00003.safetensors': '1deef51b808e3121195fade482cc3c9afb54ee348de3005284f7d62ab3269ae1',
    'ple-00003-of-00003.safetensors': '8275975ed276cc2b29105d43ddf083c9b2e0f24bbdf03c12522ac45320b251e8',
}
_TABLES = dict(zip(SHARDS, (range(43), range(43, 86), range(86, 128))))
_ROWS = 1_250_028
MAX_ROWS = 65_536  # 32 MiB decoded across all files per request, excluding dict overhead.
_PREFIX = 'language_model.model.layers.1.ple.ple_embedding.ngram_embedding.shards.'
_FIELDS = {'weight': ('U32', 16), 'scales': ('BF16', 4), 'biases': ('BF16', 4)}


def _plan(rows, tables):
    if not isinstance(rows, (set, frozenset)) or len(rows) > MAX_ROWS:
        raise ValueError(f'expected a set of at most {MAX_ROWS} PLE addresses')
    selected = {}
    for pair in rows:
        if (type(pair) is not tuple or len(pair) != 2 or any(type(i) is not int for i in pair)
                or not 0 <= pair[0] < 128 or not 0 <= pair[1] < _ROWS):
            raise ValueError('invalid PLE (shard, local row)')
        shard, index = pair
        if shard in tables:
            selected.setdefault(shard, []).append(index)
    return selected


def _gather(source, name, indices):
    """Combine adjacent requests, but never read through a gap."""
    pieces = []
    start = end = indices[0]
    for i in indices[1:]:
        if i != end + 1:
            pieces.append(source.rows(name, start, end + 1))
            start = i
        end = i
    pieces.append(source.rows(name, start, end + 1))
    return np.concatenate(pieces)


def read_shard(path, rows):
    """Verify one full file and return only its requested float32[128] vectors.

    Pass the same address set to each file. The caller checks union coverage.
    Even a file with no matching addresses must pass the digest check.
    """
    path = Path(path)
    if path.name not in _TABLES:
        raise ValueError('unknown PLE file')
    tables = _TABLES[path.name]
    selected = _plan(rows, tables)
    result = {}
    with SafeTensorSet([path], expected={path: SHARDS[path.name]}, max_bytes=64*MAX_ROWS) as source:
        if len(source) != len(tables) * len(_FIELDS):
            raise ValueError('unexpected PLE inventory')
        for shard in tables:
            prefix = f'{_PREFIX}{shard}.'
            for field, (dtype, width) in _FIELDS.items():
                name = prefix + field
                if (name not in source or source.dtype(name) != dtype
                        or source.shape(name) != (_ROWS, width)):
                    raise ValueError(f'invalid PLE tensor {name}')
            if shard not in selected:
                continue
            indices = sorted(selected[shard])
            packed, scales, biases = (_gather(source, prefix + field, indices)
                                      for field in ('weight', 'scales', 'biases'))
            # Four words per affine group. Within each word the low nibble comes first.
            shifts = np.arange(0, 32, 4, dtype=np.uint32)
            codes = ((packed[:, :, None] >> shifts) & 15).astype(np.float32)
            with np.errstate(over='raise', invalid='raise'):
                vectors = codes.reshape(-1, 4, 32) * scales[:, :, None] + biases[:, :, None]
            for i, vector in zip(indices, vectors.reshape(-1, 128), strict=True):
                result[shard, i] = vector.copy()
        if source.bytes_read != 80 * len(result):
            raise ArithmeticError('unexpected PLE payload read volume')
    return result
