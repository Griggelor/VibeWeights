"""Verify the two original ZIPs offline, then measure the actual rounded updates."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np

from check_transfer03 import ARCHIVE, digest, read
from pt02_data import check


def tensor(data, key, record):
    delta = key == "delta"
    check(sha256(data).hexdigest() == record["delta_sha256" if delta else "weight_file_sha256"],
          "original " + key)
    end = 8 + int.from_bytes(data[:8], "little")
    shape = [3072, 8192]
    dtype = "F32" if delta else "BF16"
    check(json.loads(data[8:end]) == {key: dict(dtype=dtype, shape=shape,
          data_offsets=[0, len(data) - end])}, "safetensors layout")
    raw = memoryview(data)[end:]
    if delta:
        return np.frombuffer(raw, dtype="<f4").reshape(shape)
    h = sha256(b"torch.bfloat16" + json.dumps(shape).encode())
    h.update(raw)
    check(h.hexdigest() == record["weight_tensor_sha256"], "stored tensor")
    bits = np.frombuffer(raw, dtype="<u2").reshape(shape)
    return (bits.astype("<u4") << 16).view("<f4")


def verify(folder):
    pins = {a["name"]: a["digest"] for a in read(ARCHIVE / "manifest.json")["artifacts"]}
    training = read(ARCHIVE / "training.json")
    out, deltas = {}, []
    parent = None
    for arm in ("ce", "contrast"):
        meta = training["arms"][arm]
        path = folder / ("weights-" + arm + ".zip")
        check("sha256:" + digest(path) == pins[path.stem], "original zip")
        with ZipFile(path) as z:
            check(sorted(z.namelist()) == [arm + "-delta.safetensors", arm + ".safetensors"], "zip entries")
            d = tensor(z.read(arm + "-delta.safetensors"), "delta", meta)
            w = tensor(z.read(arm + ".safetensors"), "weight", meta)
        base = w - d
        check(np.isfinite(base).all() and np.array_equal(base + d, w), "reversible update")
        if parent is not None:
            # FP32 subtraction can lose bits when a tiny initial weight
            # becomes large. Count disagreements, then test compatibility of
            # the more precise candidates in both forward directions.
            disagree = parent != base
            out["reverse_disagreements"] = int(disagree.sum())
            out["max_reverse_discrepancy"] = float(np.max(np.abs(parent - base)))
            old = deltas[0]
            prev = parent + old
            parent = np.where(np.abs(old) <= np.abs(d), parent, base)
            check(not np.any(parent.view("<u4") & 65535) and
                  np.array_equal(prev - parent, old) and np.array_equal(w - parent, d)
                  and np.array_equal(parent + old, prev) and np.array_equal(parent + d, w),
                  "compatible shared BF16 input")
        else:
            parent = base
        # The trace identities for the first two spectral moments avoid selecting a rank.
        x = d.astype(np.float64)
        gram = x @ x.T
        energy = np.trace(gram)
        out[arm] = dict(changed=int(np.count_nonzero(d)), elements=d.size,
                        fraction=float(np.count_nonzero(d) / d.size),
                        frobenius=float(np.sqrt(energy)),
                        participation=float(energy**2 / np.sum(gram * gram)))
        deltas.append(d)
        del x, gram, w
    out["cosine"] = float(np.einsum("ij,ij->", *deltas, dtype=np.float64) /
                          (out["ce"]["frobenius"] * out["contrast"]["frobenius"]))
    out["compatible_input_fp32_le_sha256"] = sha256(parent.astype("<f4", copy=False).tobytes()).hexdigest()
    return out


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    print(json.dumps(verify(parser.parse_args().folder), indent=2, allow_nan=False))
