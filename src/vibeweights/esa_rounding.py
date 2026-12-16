"""Research-only BF16 material boundary. Bit-exact RNE, bounded FP32 blocks."""
import hashlib
import json
import numpy as np


def bf16_decode(bits):
    a = np.asarray(bits)
    if a.dtype != np.uint16:
        raise ValueError("BF16 storage must be uint16 bits")
    return (a.astype(np.uint32) << np.uint32(16)).view(np.float32)


def bf16_encode(values):
    a = np.asarray(values, dtype=np.float32)
    if not np.isfinite(a).all():
        raise ValueError("nonfinite FP32 input")
    b = a.view(np.uint32)
    r = ((b + np.uint32(0x7fff) + ((b >> np.uint32(16)) & np.uint32(1)))
         >> np.uint32(16)).astype(np.uint16)
    if np.any((r & np.uint16(0x7f80)) == np.uint16(0x7f80)):
        raise ValueError("BF16 rounding overflow")
    return r


def _check(parent, a, b, child, block):
    p, a, b = np.asarray(parent), np.asarray(a), np.asarray(b)
    if p.ndim != 2 or p.dtype != np.uint16 or min(p.shape) < 1:
        raise ValueError("parent must be nonempty BF16 bit matrix")
    if a.ndim != 2 or b.ndim != 2 or a.dtype != np.float32 or b.dtype != np.float32:
        raise ValueError("factors must be FP32 matrices")
    if not 1 <= a.shape[1] == b.shape[1] <= 16 or (a.shape[0], b.shape[0]) != p.shape:
        raise ValueError("factor rank/shape mismatch")
    if not np.isfinite(a).all() or not np.isfinite(b).all():
        raise ValueError("nonfinite factor")
    if (type(block) is not tuple or len(block) != 2 or
        any(type(v) is not int or v < 1 or v > 2048 for v in block)):
        raise ValueError("invalid bounded block")
    if child is not None:
        child = np.asarray(child)
        if child.dtype != np.uint16 or child.shape != p.shape:
            raise ValueError("child identity/shape mismatch")
    return p, a, b, child


def _tiles(p, block):
    for i in range(0, p.shape[0], block[0]):
        for j in range(0, p.shape[1], block[1]):
            yield slice(i, min(i + block[0], p.shape[0])), slice(j, min(j + block[1], p.shape[1]))


def _prediction(p, a, b, i, j):
    base = bf16_decode(p[i, j])
    if not np.isfinite(base).all():
        raise ValueError("nonfinite parent")
    with np.errstate(over="raise", invalid="raise"):
        raw = a[i] @ b[j].T
        pred = bf16_encode(base + raw)
    return base, raw, pred


def materialize(parent, a, b, block=(128, 1024)):
    p, a, b, _ = _check(parent, a, b, None, block)
    out = np.empty(p.shape, dtype=np.uint16)
    for i, j in _tiles(p, block):
        _, _, out[i, j] = _prediction(p, a, b, i, j)
    return out


def digest(array):
    """Shape/dtype plus little-endian contiguous bytes, bounded by rows."""
    x = np.asarray(array)
    if x.ndim != 2 or x.dtype not in (np.dtype("uint16"), np.dtype("float32")):
        raise ValueError("unsupported identity array")
    h = hashlib.sha256()
    h.update(json.dumps([x.dtype.name, list(x.shape)], separators=(",", ":")).encode())
    dtype = "<u2" if x.dtype == np.uint16 else "<f4"
    for i in range(0, x.shape[0], 128):
        h.update(np.ascontiguousarray(x[i:i+128], dtype=dtype).tobytes())
    return h.hexdigest()


def audit(parent, a, b, child, block=(128, 1024)):
    p, a, b, c = _check(parent, a, b, child, block)
    if c is None:
        raise ValueError("actual child required")
    counts = dict(coordinates=0, changed=0, intended_nonzero=0,
                  annihilated=0, unexpected_change=0, bit_mismatch=0, numeric_mismatch=0)
    sums = dict(parent_sq=0., intended_sq=0., actual_sq=0.,
                actual_vs_intended_sq=0., predicted_vs_intended_sq=0., actual_vs_predicted_sq=0.)
    max_block = 0
    for i, j in _tiles(p, block):
        base, raw, pred = _prediction(p, a, b, i, j)
        actual = bf16_decode(c[i,j])
        if not np.isfinite(actual).all():
            raise ValueError("nonfinite child")
        base, raw, actual = base.astype(np.float64), raw.astype(np.float64), actual.astype(np.float64)
        predicted = bf16_decode(pred).astype(np.float64)
        delta, predicted_delta = actual-base, predicted-base
        n = raw != 0
        changed = delta != 0
        counts["coordinates"] += raw.size
        counts["changed"] += int(np.count_nonzero(changed))
        counts["intended_nonzero"] += int(np.count_nonzero(n))
        counts["annihilated"] += int(np.count_nonzero(n & ~changed))
        counts["unexpected_change"] += int(np.count_nonzero(~n & changed))
        counts["bit_mismatch"] += int(np.count_nonzero(c[i,j] != pred))
        counts["numeric_mismatch"] += int(np.count_nonzero(actual != predicted))
        for key, x in (("parent_sq",base),("intended_sq",raw),("actual_sq",delta),
                       ("actual_vs_intended_sq",delta-raw),
                       ("predicted_vs_intended_sq",predicted_delta-raw),
                       ("actual_vs_predicted_sq",actual-predicted)):
            sums[key] += float(np.sum(x*x, dtype=np.float64))
        max_block=max(max_block,raw.size)
    norms={k.removesuffix("_sq")+"_norm":float(np.sqrt(v)) for k,v in sums.items()}
    norm=norms["intended_norm"]
    parent_norm=norms["parent_norm"]
    return dict(schema="esa0d.bf16.v1",shape=list(p.shape),factor_rank=a.shape[1],
                parent_sha256=digest(p),child_sha256=digest(c),
                factor_a_sha256=digest(a),factor_b_sha256=digest(b),
                counts=counts,norms=norms,block=list(block),max_block_elements=max_block,
                rounding_relative_error=norms["predicted_vs_intended_norm"]/norm if norm else None,
                actual_relative_error=norms["actual_vs_intended_norm"]/norm if norm else None,
                actual_relative_parent_change=norms["actual_norm"]/parent_norm if parent_norm else None,
                predicted_bits_exact=counts["bit_mismatch"]==0,
                native_semantic_evidence=False)


def run_report():
    rng=np.random.default_rng(20261219)
    m,n=3072,8192
    p=bf16_encode(rng.normal(0,.02,size=(m,n)).astype(np.float32))
    a=rng.standard_normal((m,4)).astype(np.float32)
    b=rng.standard_normal((n,4)).astype(np.float32)
    # Frobenius of factor product via small Gram matrices, no ambient delta.
    norm=float(np.sqrt(np.sum((a.astype(np.float64).T@a.astype(np.float64))*
                              (b.astype(np.float64).T@b.astype(np.float64)))))
    pn=0.
    for i,j in _tiles(p,(128,1024)):
        x=bf16_decode(p[i,j]).astype(np.float64)
        pn+=float(np.sum(x*x))
    rows=[]
    for ratio in (.0001,.001,.01,.03):
        aa=(a*(ratio*np.sqrt(pn)/norm)).astype(np.float32)
        c=materialize(p,aa,b)
        r=audit(p,aa,b,c)
        assert r["predicted_bits_exact"]
        rows.append(dict(target_relative_norm=ratio,**r))
    return dict(schema="esa0d.synthetic.v1",synthetic=True,rows=rows)


if __name__=="__main__":
    print(json.dumps(run_report(),sort_keys=True,allow_nan=False))
