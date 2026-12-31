"""Lossless LE storage comparisons. No states or fingerprints leave the laboratory."""
import argparse
from collections import Counter
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np
from vibeweights import compact11lh as lh

if __package__:
    from . import cumulative11le as le
else:
    import cumulative11le as le

kl = le.kl
STEPS = (0, 5, 10)


def detached(packet, later):
    data = BytesIO()
    np.savez(data, packet=np.frombuffer(packet, dtype='u1'), lessons=later)
    with TemporaryDirectory() as work:
        result = subprocess.run([sys.executable, '-I', '-B', '-W', 'error', lh.__file__],
                                cwd=work, input=data.getvalue(), capture_output=True,
                                check=True, timeout=120)
    return json.loads(result.stdout)


def measure(state):
    compact = lh.Compact.from_state(state)
    ref = state.dump()
    sizes = dict(npz=len(ref))
    for label, sparse, compressed in (
            ('compressed_npz', False, True), ('compact_npz', True, False), ('compact_zip', True, True)):
        raw = lh.dump(compact if sparse else state, compressed=compressed)
        restored = lh.load(raw).expand() if sparse else lh.State.load(raw)
        if restored.dump() != ref:
            raise ArithmeticError('LH round trip changed LE statistics')
        sizes[label] = len(raw)
    return sizes


def evaluate(local, banks, prior=None):
    if (local.shape != (8, 26, 2048) or tuple(banks) != kl.MODES
            or any(w.shape != (8, 2048) for w in banks.values())):
        raise ValueError('incompatible LH school')
    if prior is not None and any(kl.jo.stamp(bank) != prior[0]['cases'][mode]['revision']
                                 for mode, bank in banks.items()):
        raise ValueError('wrong LH teacher')
    state = lh.State.start(local[:, :6], le.teachers(local[:, :2], banks))
    rows = detached(lh.dump(lh.Compact.from_state(state)), local[:, 6:])
    samples = []
    for t, actual in zip(range(11), rows, strict=True):
        n = 6+2*t
        if t:
            state = state.advance(local[:, n-2:n])
        seen = local[:, :n]
        mask = seen.any(axis=(0, 1))
        if not np.array_equal(mask, lh.occupied(state)):
            raise ArithmeticError('LH support differs from local feature mask')
        own = kl.teach(seen)
        if prior is not None and kl.jo.stamp(own) != prior[t+2]['own'][0]:
            raise ArithmeticError('different LH local reference')
        expected = [sha256(state.dump()).hexdigest(),
                    sha256(state.heads().astype('<i4').tobytes()).hexdigest(),
                    sha256(own.astype('<i4').tobytes()).hexdigest()]
        if actual != expected:
            raise ArithmeticError(f'LH restart, head or withdrawal mismatch at step {t+2}')
        if t in STEPS:
            hard = lh.State.load(state.dump(single=True))
            samples.append(dict(active=int(mask.sum()), shared=measure(state), hard=measure(hard)))
    return samples


def aggregate(rows):
    totals = Counter()
    wins = Counter()
    for row in rows:
        totals.update(row)
        for label, size in row.items():
            if label != 'compact_zip':
                wins[label] += int(row['compact_zip'] < size)
    return dict(bytes=dict(totals), smaller_than=dict(wins))


def cohort(jobs):
    samples = [evaluate(local, banks, prior) for local, banks, prior in jobs]
    if len(samples) != 16:
        raise ValueError('incomplete LH cohort')
    stages = []
    for step, group in zip(STEPS, zip(*samples, strict=True), strict=True):
        active = [g['active'] for g in group]
        stages.append(dict(examples=48+16*step, active=sum(active), minimum=min(active),
                           maximum=max(active), width=2048, receivers=len(active),
                           shared=aggregate([g['shared'] for g in group]),
                           hard=aggregate([g['hard'] for g in group])))
    return dict(storage=stages, restarts=len(samples), states=len(samples)*11,
                heads=len(samples)*11*len(le.ORDER), withdrawals=len(samples)*11,
                round_trips=len(samples)*len(STEPS)*2*3)


def run(folder, originals=None):
    raw = (Path(folder)/'kl.json').read_bytes()
    if kl.jo.digest(raw) != le.study.kq.KL:
        raise ValueError('different KL reference')
    schools = json.loads(raw)['schools']
    train, _ = kl.pools(folder)
    jobs = ((local, banks, schools[2*j+side]['stages']) for j, examples in enumerate(train)
            for side, local, _, banks in kl.prepare(examples, 28100+j))
    result = dict(schema='vw-compact-1', published=0, development=True,
                  kl=le.study.kq.KL, kk=cohort(jobs))
    if originals is not None:
        result['ks'] = cohort((local, banks, None) for _, local, banks in le.ks_jobs(originals))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--originals', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists() or args.output.is_symlink():
        raise FileExistsError('LH output exists')
    data = kl.jo.wire(run(args.folder, args.originals)) + b'\n'
    args.output.parent.mkdir(exist_ok=True, parents=True)
    with args.output.open('xb') as out:
        out.write(data)


if __name__ == '__main__':
    main()
