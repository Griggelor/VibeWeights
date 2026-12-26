"""Choose recipient memories without inspecting an incoming capsule."""
import numpy as np


def winning_gate(receiver, x):
    """Gate value of the incumbent, including the zero floor of the base."""
    best = np.zeros(len(x))
    with np.errstate(over="raise", invalid="raise"):
        for member in receiver._heads.values():
            gate = member.gate
            scores = np.einsum("ij,j->i", x, gate[:-1]) + gate[-1]
            np.maximum(best, scores, out=best)
    return best


def select_reserve(receiver, reserve, *, mode, seed, sizes=(250, 100, 100)):
    """Keep one fifth per contiguous block, or a full independent copy."""
    x = np.asarray(reserve)
    sizes = tuple(sizes)
    if (not sizes or any(type(n) is not int or n <= 0 or n % 5 for n in sizes)
            or x.shape != (sum(sizes), 480) or x.dtype != np.float64
            or not np.isfinite(x).all()):
        raise ValueError("invalid FP64 reserve or block sizes")
    if mode == "full":
        return x.copy()
    if mode == "targeted":
        best = winning_gate(receiver, x)
        confidence = receiver.predict(x)[0].max(axis=1)
    elif mode == "random":
        rng = np.random.default_rng(seed)
    else:
        raise ValueError("unknown selection mode")
    indices = []
    start = 0
    for n in sizes:
        if mode == "random":
            keep = rng.choice(n, n // 5, replace=False)
        else:
            block = slice(start, start + n)
            keep = np.lexsort((-confidence[block], best[block]))[:n // 5]
        indices.append(start + np.sort(keep))
        start += n
    return x[np.concatenate(indices)]


def pack_reserve(x):
    """Fixed-layout local buffer. Row scales followed by signed samples."""
    x = np.asarray(x)
    if (x.ndim != 2 or not len(x) or x.shape[1] != 480 or x.dtype != np.float64
            or not np.isfinite(x).all()):
        raise ValueError("invalid FP64 recordings")
    peaks = np.abs(x).max(axis=1)
    with np.errstate(over="ignore", under="ignore"):
        scales = np.where(peaks == 0, 1., peaks / 127.).astype("<f4")
    if not np.isfinite(scales).all() or (scales <= 0).any():
        raise ValueError("unrepresentable scale")
    q = np.clip(np.rint(x / scales[:, None]), -127, 127).astype(np.int8)
    return scales.tobytes() + q.tobytes()


def unpack_reserve(blob, rows=450):
    """Restore one local memory with known record count, without calibration."""
    if type(blob) is not bytes or type(rows) is not int or rows <= 0 or len(blob) != 484 * rows:
        raise ValueError("wrong reserve size")
    scales = np.frombuffer(blob, "<f4", count=rows)
    q = np.frombuffer(blob, np.int8, offset=4 * rows).reshape(rows, 480)
    if not np.isfinite(scales).all() or (scales <= 0).any() or (q == -128).any():
        raise ValueError("invalid compressed reserve")
    return q * scales.astype(np.float64)[:, None]
