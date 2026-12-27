"""Audit all 20 calibration pairs. Only the recipient's readouts survive the restart."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile

import numpy as np

from vibeweights import expert11cp as cp
from vibeweights.tensor11cn import SafeTensorSet

SOURCE = 'bf8fffd8140240d06dc8fc712d13d69ba29696a34a74111db6fbfff4a1847f76'
PAIRS = tuple(f'cal{i}_{c}' for i in range(10, 20) for c in range(2))


def relative(y, ref):
    return float(np.linalg.norm(y-ref)/max(1e-14, np.linalg.norm(ref)))


def restart(heads, x):
    # The subprocess sees only the folded readout and fresh probe inputs.
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        np.savez(path/'heads.npz', **{k: np.vstack([w, b]) for k, (w, b) in heads.items()})
        np.save(path/'inputs.npy', x)
        code = ("import numpy as n; h=n.load('heads.npz',allow_pickle=False); "
                "x=n.load('inputs.npy',allow_pickle=False); "
                "n.save('out.npy', n.column_stack([x@h[k][:-1]+h[k][-1] for k in sorted(h)]))")
        subprocess.run([sys.executable, '-I', '-c', code], cwd=path, check=True, timeout=30)
        return np.load(path/'out.npy', allow_pickle=False)


def test_pair(d, p, other, x, heads):
    if (d.shape != (2048, 4) or p.shape != (4, 2048) or other.shape != p.shape or
            any(a.dtype != np.float32 or not np.isfinite(a).all() for a in (d, p, other))):
        raise ValueError('incompatible calibration factors')

    def op(z):
        return z - .5*(z @ p.T) @ d.T

    # Independent dense reference, not used to obtain the recipient weights.
    ref = x.astype(float) @ (np.eye(2048)-.5*d.astype(float) @ p.astype(float)).T
    target = np.column_stack([ref@w+b for k, (w, b) in sorted(heads.items())])
    folded = cp.fold(heads, p.T, d.T)
    actual = restart(folded, x)
    null = x.astype(float) - (x @ p.T).astype(float) @ d.astype(float).T
    metrics = dict(projector=float(np.max(np.abs(p.astype(float) @ d-np.eye(4)))),
                   half=relative(op(d.T), d.T*.5), kernel=relative(op(null), null),
                   dense=relative(op(x), ref), folded=relative(actual, target))
    controls = dict(wrong_pair=relative(x-.5*(x@other.T)@d.T, ref),
                    permuted=relative(x-.5*(x@p.T)@d.T[::-1], ref),
                    bypass=relative(x, ref))
    work = cp.compare(op, x, heads)
    environment = cp.verify_environment(op, x[0], ref[0].astype(np.float32))
    return dict(errors=metrics, controls=controls, work=work, environment=environment,
                passed=max(metrics.values()) < .0001 and min(controls.values()) > .0001
                and work['argmax_differences'] == work['argmax_differences_vs_dense'] == 0)


def run(path):
    heads = cp.probes()
    base = b''.join(v.tobytes() for seq in heads.values() for v in seq)
    x = np.random.default_rng(413).normal(size=(64, 2048)).astype(np.float32)
    rows = {}
    with SafeTensorSet([path], expected={path: SOURCE}) as f:
        if set(f) != {f'{name}_{k}' for name in PAIRS for k in range(2)}:
            raise ValueError('unexpected inventory')
        for i, key in enumerate(PAIRS):
            # Shift one layer, same calibration corpus.
            wrong = PAIRS[(i+2) % len(PAIRS)]
            rows[key] = test_pair(f[key+'_0'], f[key+'_1'], f[wrong+'_1'], x, heads)
    if base != b''.join(v.tobytes() for seq in heads.values() for v in seq):
        raise AssertionError('original heads changed')
    return dict(sha256=SOURCE, original_heads=sha256(base).hexdigest(),
                passed=sum(r['passed'] for r in rows.values()), rows=rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--file', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        parser.error('output already exists')
    data = run(args.file)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open('x') as out:
        json.dump(data, out, sort_keys=True, allow_nan=False, separators=(',', ':'))
        out.write('\n')
    print('passed', data['passed'], '/', len(PAIRS))


if __name__ == '__main__':
    main()
