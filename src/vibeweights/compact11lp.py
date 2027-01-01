"""Lossless storage for signed LG students. Sensitive local laboratory data.

Binding detects corruption, not authorship. Read trusted local packets only.
Expansion restores the original width before computing any update or head.
"""
from io import BytesIO

import numpy as np

from .prior11lg import Student, le


def _columns(student):
    # Bitwise occupancy preserves even negative zero. A donor can contribute
    # to any track at a feature entirely absent from the local factor.
    local = student.factor.view(np.uint64).any(axis=0)
    union = local | student.signed.view(np.uint64).any(axis=(1, 2))
    return local, union


def dump(student):
    """Encode an LG student with all factor rows and the original track order."""
    if type(student) is not Student:
        raise ValueError('expected an LG student')
    local, union = _columns(student)
    f, b = student.factor, student.signed
    layout = np.array([1, len(b), f.flags.f_contiguous, b.flags.f_contiguous], dtype='<i8')
    fields = dict(layout=layout, masks=np.packbits([local, union], axis=1),
                  factor=np.ascontiguousarray(f[:, local]), signed=b[union])
    meta = le.bind(student.count, student.energy, **fields)
    buf = BytesIO()
    np.savez_compressed(buf, meta=meta, **fields)
    return buf.getvalue()


def load(raw):
    """Check all role, order and layout bindings before expanding a packet."""
    with np.load(BytesIO(raw), allow_pickle=False) as archive:
        if sorted(archive.files) != ['factor', 'layout', 'masks', 'meta', 'signed']:
            raise ValueError('unexpected LP packet members')
        fields = dict(archive)
    count, energy = le.checked(fields.pop('meta'), **fields)
    layout, masks = fields['layout'], fields['masks']
    if layout.dtype != np.dtype('<i8') or layout.shape != (4,):
        raise ValueError('invalid LP layout')
    version, width, order_f, order_b = layout.tolist()
    if (version != 1 or width < 1 or order_f not in (0, 1) or order_b not in (0, 1)
            or masks.dtype != np.uint8 or masks.shape != (2, (width + 7) // 8)):
        raise ValueError('invalid LP layout or masks')
    bits = np.unpackbits(masks, axis=1)
    local, union = bits[:, :width].astype(bool)
    if bits[:, width:].any() or not local.any() or (local & ~union).any():
        raise ValueError('invalid LP padding or column union')
    f, b = fields['factor'], fields['signed']
    if (f.dtype != np.float64 or b.dtype != np.float64
            or f.shape != (min(count, width), local.sum())
            or b.ndim != 3 or len(b) != union.sum() or not b.size):
        raise ValueError('invalid LP dimensions')
    factor = np.zeros((len(f), width), order='CF'[order_f])
    signed = np.zeros((width, *b.shape[1:]), order='CF'[order_b])
    factor[:, local] = f
    signed[union] = b
    student = Student(count, energy, factor, signed)
    if not np.array_equal(_columns(student), (local, union)):
        raise ValueError('redundant LP columns')
    return student
