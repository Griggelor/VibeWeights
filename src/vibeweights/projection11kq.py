"""Learn signed, many-to-many weight contributions from local lessons only.

A projection is temporary. Always rebuild from the unmodified local head
and currently available donor rows, never from yesterday's compiled head.
"""
import numpy as np

from .intent11jo import unit, ridge

SCALE = 32768
MODES = ('project', 'raw', 'weaker', 'single')


def _rows(bank, own):
    if bank is None:
        return np.empty((0, own.shape[1]), dtype=np.int64)
    if (type(bank) is not np.ndarray or bank.ndim != 2 or bank.dtype.kind != 'i'
            or bank.shape[1] != own.shape[1] or not len(bank)
            or int(bank.max()) > SCALE or int(bank.min()) < -SCALE):
        raise ValueError('incompatible offered directions')
    original = {x.astype('<i4').tobytes() for x in own}
    rows = {x.astype('<i4').tobytes():x for x in bank if x.any()}
    return np.array([rows[key] for key in sorted(rows.keys()-original)],
                    dtype=np.int64).reshape(-1,own.shape[1])


def _compile(own, rows, coefficients):
    if len(rows)*SCALE**2 >= 2**63:
        raise ArithmeticError('integer accumulation overflow')
    add = coefficients @ rows
    total = own*SCALE + add
    active = add.any(axis=1) & total.any(axis=1)
    result = own.copy()
    if active.any():
        result[active] = unit(total[active])
    return result


def learn(lessons, bank, modes=('project',)):
    """Each result is (detached head, matrix in canonical donor order).

    The signed columns express separation of local classes along one donor
    direction. Within-class noise weakens that column before quantization.
    """
    if (type(lessons) is not np.ndarray or lessons.ndim != 3 or lessons.dtype.kind != 'i'
            or lessons.shape[0] < 2 or not lessons.size or int(lessons.min()) < 0
            or int(lessons.max()) > 1024 or not lessons.any(axis=-1).all()
            or lessons.shape[2]*SCALE*1024 >= 2**53):
        raise ValueError('invalid local class batches')
    if (type(modes) not in (tuple,list) or not modes
            or any(type(m) is not str or m not in MODES for m in modes)
            or len(set(modes)) != len(modes)):
        raise ValueError('invalid projection comparison')
    c,n,d = lessons.shape
    own = unit(ridge(lessons))
    rows = _rows(bank,own)
    if n < 2 or not len(rows):
        return {k:(own.copy(),np.zeros((c,len(rows)),dtype=np.int64)) for k in modes}
    responses = lessons.reshape(-1,d).astype(float) @ rows.T.astype(float)
    responses = responses.reshape(c,n,len(rows))
    # Never normalize a round-off residue from equal (non-binary) means.
    # Subtract exact sums first, with Python integers for unusually large inputs.
    exact = np.int64 if c*n*d*1024*SCALE < 2**63 else object
    sums = responses.astype(np.int64).sum(axis=1,dtype=exact)
    contrast = (c*sums - sums.sum(axis=0)).astype(float)/(c*n)
    signal = np.square(contrast).sum(axis=0)
    noise = responses.var(axis=1,ddof=1).mean(axis=0)*(c-1)/n
    active = signal > 0
    strength = np.zeros_like(signal)
    strength[active] = np.maximum(0,1-noise[active]/signal[active])
    standardized = np.zeros_like(contrast)
    standardized[:,active] = contrast[:,active]/np.sqrt(signal[active])
    result = {}
    for mode in modes:
        weights = standardized.copy()
        if mode != 'raw':
            weights *= strength
        if mode == 'weaker':
            weights *= 0.5
        if mode == 'single':
            top = (contrast == contrast.max(axis=0)) & (contrast > 0)
            weights *= top & (top.sum(axis=0) == 1)
        coefficients = np.rint(weights*SCALE).astype(np.int64)
        result[mode] = _compile(own,rows,coefficients), coefficients
    return result
