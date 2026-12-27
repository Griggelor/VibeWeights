"""Read local safetensors as data only, with bounded, independently owned arrays."""
from collections.abc import Mapping
from hashlib import sha256
import json
from math import isfinite, prod
from pathlib import Path
import stat
from threading import RLock

import numpy as np


DTYPES = {'F16': '<f2', 'BF16': '<u2', 'F32': '<f4', 'F64': '<f8', 'BOOL': '?',
          **{f'{k}{i*8}': '<'+k.lower()+str(i) for k in ('I', 'U') for i in (1, 2, 4, 8)}}


def parse_json(raw):
    def no_duplicates(pairs):
        data = dict(pairs)
        if len(data) != len(pairs):
            raise ValueError('duplicate JSON key')
        return data

    def invalid_number(_):
        raise ValueError('nonfinite JSON value')

    def finite(token):
        number = float(token)
        if not isfinite(number):
            raise ValueError('nonfinite JSON value')
        return number

    try:
        data = json.loads(raw.decode('utf-8'), object_pairs_hook=no_duplicates,
                          parse_constant=invalid_number, parse_float=finite)
    except RecursionError as exc:
        raise ValueError('JSON nesting too deep') from exc
    if type(data) is not dict:
        raise ValueError('expected JSON object')
    return data


def _stamp(f):
    import os
    info = os.fstat(f.fileno())
    if not stat.S_ISREG(info.st_mode):
        raise ValueError('expected regular file')
    return (info.st_size, info.st_mtime_ns, info.st_ctime_ns, info.st_dev, info.st_ino)


def _digest(f):
    digest = sha256()
    for block in iter(lambda: f.read(4 << 20), b''):
        digest.update(block)
    f.seek(0)
    return digest.hexdigest()


class SafeTensorSet(Mapping):
    """No executable loaders. Keep verified file descriptors until close.

    The byte limit applies per read to the returned array, not the entire shard.
    Arrays are independent of file lifetime. Concurrent filesystem writes are
    unsupported. A digest must come from a separately trusted inventory.
    """
    def __init__(self, paths, *, expected=None, max_bytes=256 << 20):
        self._lock = RLock()
        self._closed = False
        self._items = {}
        self._files = {}
        self.bytes_read = 0
        self.hashed_bytes = 0
        if type(max_bytes) is not int or max_bytes < 1:
            raise ValueError('invalid per-array byte limit')
        self._limit = max_bytes
        paths = tuple(map(Path, paths))
        if not paths or len(set(paths)) != len(paths):
            raise ValueError('empty or repeated tensor files')
        if expected is not None:
            entry_count = len(expected)
            expected = {Path(p): h for p, h in expected.items()}
            if entry_count != len(expected) or set(paths) != set(expected):
                raise ValueError('digest coverage mismatch')
        try:
            for path in paths:
                if path.is_symlink() or not path.is_file():
                    raise ValueError('regular, unlinked tensor file required')
                handle = path.open('rb')
                self._files[handle] = stamp = _stamp(handle)
                if expected is not None:
                    if _digest(handle) != expected[path]:
                        raise ValueError('tensor digest mismatch')
                    self.hashed_bytes += stamp[0]
                self._index(handle, stamp[0])
                self._check(handle)
        except BaseException:
            self.close()
            raise

    def _index(self, f, size):
        n = int.from_bytes(f.read(8), 'little')
        if not 2 <= n <= min(size-8, 32 << 20):
            raise ValueError('invalid tensor header size')
        data = parse_json(f.read(n))
        meta = data.pop('__metadata__', None)  # MLX uses null here.
        if meta is not None and (not isinstance(meta, dict) or
                                 any(not isinstance(v, str) for v in meta.values())):
            raise ValueError('invalid metadata')
        intervals = []
        for name, spec in data.items():
            if (not name or name in self._items or type(spec) is not dict or
                    set(spec) != {'dtype', 'shape', 'data_offsets'}):
                raise ValueError('duplicate or invalid tensor entry')
            kind, shape, offsets = spec['dtype'], spec['shape'], spec['data_offsets']
            if (type(kind) is not str or kind not in DTYPES or type(shape) is not list
                    or len(shape) > 32 or any(type(d) is not int or not 0 <= d < 2**40 for d in shape)
                    or prod(max(1, d) for d in shape) >= 2**60 or type(offsets) is not list
                    or len(offsets) != 2 or any(type(i) is not int or i < 0 for i in offsets)):
                raise ValueError('unsupported tensor type, dimensions or offsets')
            start, end = offsets
            if end - start != prod(shape)*np.dtype(DTYPES[kind]).itemsize:
                raise ValueError('inconsistent tensor size')
            intervals.append((start, end))
            self._items[name] = (f, n+8+start, tuple(shape), kind)
        cursor = 0
        for start, end in sorted(intervals):
            if start != cursor:
                raise ValueError('tensor overlap or hole')
            cursor = end
        if not intervals or cursor != size-n-8:
            raise ValueError('incomplete or trailing data')

    def _check(self, f):
        if self._closed or self._files[f] != _stamp(f):
            raise ValueError('tensor source closed or changed')

    def __contains__(self, name):
        return name in self._items

    def __iter__(self):
        return iter(self._items)

    def __len__(self):
        return len(self._items)

    def shape(self, name):
        return self._items[name][2]

    def dtype(self, name):
        return self._items[name][3]

    def __getitem__(self, name):
        return self._read(name, ())

    def slice(self, name, index):
        """Load a single row or an indexed prefix without expanding other experts."""
        return self._read(name, index if type(index) is tuple else (index,))

    def rows(self, name, start, stop):
        """Read a contiguous, nonempty span without decoding an entire table."""
        shape = self.shape(name)
        if (type(start) is not int or type(stop) is not int or not shape
                or not 0 <= start < stop <= shape[0]):
            raise ValueError('invalid tensor rows')
        return self._read(name, (), (start, stop))

    def _read(self, name, indices, span=None):
        f, offset, shape, kind = self._items[name]
        dtype = np.dtype(DTYPES[kind])
        for index in indices:
            if type(index) is not int or not shape or not 0 <= index < shape[0]:
                raise ValueError('invalid tensor index')
            shape = shape[1:]
            offset += index * prod(shape) * dtype.itemsize
        if span is not None:
            start, end = span
            offset += start * prod(shape[1:]) * dtype.itemsize
            shape = (end-start, *shape[1:])
        count = prod(shape)
        if count * (4 if kind == 'BF16' else dtype.itemsize) > self._limit:
            raise ValueError('tensor exceeds per-array budget, use slice')
        with self._lock:
            self._check(f)
            f.seek(offset)
            raw = f.read(count * dtype.itemsize)
            self._check(f)
            if len(raw) != count * dtype.itemsize:
                raise ValueError('truncated tensor')
            self.bytes_read += len(raw)
        if kind == 'BOOL' and np.any(np.frombuffer(raw, np.uint8) > 1):
            raise ValueError('invalid boolean encoding')
        values = np.frombuffer(raw, dtype=dtype)
        if kind == 'BF16':
            values = (values.astype(np.uint32) << 16).view(np.float32)
        if values.dtype.kind == 'f' and not np.isfinite(values).all():
            raise ValueError('nonfinite tensor')
        values.flags.writeable = False
        return values.reshape(shape)

    def close(self):
        with self._lock:
            self._closed = True
            for f in self._files:
                f.close()

    def __enter__(self):
        if self._closed:
            raise ValueError('closed')
        return self

    def __exit__(self, *exc):
        self.close()
