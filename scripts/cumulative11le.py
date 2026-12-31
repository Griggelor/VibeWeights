"""PT11LE. Cumulative JO with the early LA teachers, only on KK and KS."""
import argparse
from io import BytesIO
import json
from pathlib import Path
from random import Random
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np
from vibeweights import cumulative11le as le
from vibeweights import sparse11la as la
from vibeweights.portable11jo import pack, predict

if __package__:
    from . import sparse11la as study
else:
    import sparse11la as study

kl = study.kl
ORDER = ('hard', 'self', *(f'{mode}/{k}' for mode in kl.MODES for k in ('sparse', 'mutual')))


def teachers(initial, banks):
    own = kl.teach(initial)
    result = [own]
    for bank in banks.values():
        local, rows, _, _, selected = la.project(initial, bank)
        if not np.array_equal(local, own):
            raise ArithmeticError('LE local teacher changed')
        slots = kl.jy.ju.links(own, bank, 0)['mutual']
        mutual = kl.jy.compile_head(own, [(bank, slots, 2 * (slots >= 0).astype(np.int64))])
        result.extend((la.compile_head(own, rows, selected), mutual))
    return np.stack(result)


def detached(state, later):
    """The continuation receives no individual initial examples, labels or teachers."""
    data = BytesIO()
    np.savez(data, state=np.frombuffer(state.dump(), dtype='u1'), lessons=later)
    with TemporaryDirectory() as work:
        result = subprocess.run([sys.executable, '-I', '-B', '-W', 'error', le.__file__],
                                cwd=work, input=data.getvalue(), capture_output=True,
                                check=True, timeout=120)
    with np.load(BytesIO(result.stdout), allow_pickle=False) as out:
        if sorted(out.files) != ['heads', 'sizes']:
            raise ValueError('unexpected LE output')
        heads, sizes = out['heads'], out['sizes']
    d, count, c = state.moments.shape
    if (heads.shape != (11, count, c, d) or heads.dtype != np.int64
            or heads.max() > 32768 or heads.min() < -32768
            or sizes.dtype != np.int64 or sizes.shape != (11, 5)
            or sizes[0, 1] != len(state.dump()) or (sizes <= 0).any()):
        raise ValueError('incompatible LE history')
    return heads, sizes.tolist()


def reference(lessons, teachers):
    """Independent full JO dual fit, with the original LA normalized teacher targets."""
    c, n, d = lessons.shape
    x = lessons.reshape(-1, d).astype(float)
    y = np.eye(c).repeat(n, axis=0)
    fresh = np.tile((np.arange(n) >= 2) & (np.arange(n) < 6), c)
    inputs = x[fresh] / np.linalg.norm(x[fresh], axis=1, keepdims=True)
    branches = []
    for teacher in teachers:
        evidence = np.maximum(0, inputs @ teacher.astype(float).T)
        mass = evidence.sum(axis=1, keepdims=True)
        soft = np.divide(evidence, mass, out=y[fresh].copy(), where=mass > 0)
        targets = y.copy()
        targets[fresh] = (y[fresh] + soft) / 2
        branches.append(targets)
    penalty = np.sum(x*x) / len(x)
    w = x.T @ np.linalg.solve(x @ x.T + penalty * np.eye(len(x)), np.hstack(branches))
    q = np.rint(w.T * 10**9).astype(np.int64)
    return kl.jy.ju.unit(q).reshape(len(teachers), c, d)


def evaluate(ledger, school, local, banks, exam=None, prior=None):
    if (local.shape != (8, 26, 2048) or tuple(banks) != kl.MODES
            or any(w.shape != (8, 2048) for w in banks.values())
            or (exam is not None and exam.shape != (8, 10, 2048))):
        raise ValueError('incompatible LE inputs')
    faculty = teachers(local[:, :2], banks)
    if prior is not None and any(kl.jo.stamp(bank) != prior[0]['cases'][mode]['revision']
                                 for mode, bank in banks.items()):
        raise ValueError('wrong KL teachers')
    initial = le.State.start(local[:, :6], faculty)
    history, sizes = detached(initial, local[:, 6:])
    ledger.cost.update(receivers=1, restarts=1, students=len(ORDER), updates=10*len(ORDER),
                       teaching_scores=32*len(faculty))
    # This separate comparison retains the old local questions and teacher
    # responses, neither of which are an input to the isolated continuation.
    previous = np.stack([la.student(local[:, :6], w)
                         for w in [np.zeros_like(faculty[0]), *faculty]])
    for offset, heads in enumerate(history):
        t = 2 + offset
        n = 2 + 2*t
        lessons = local[:, :n]
        if offset:
            previous = np.stack([la.advance(h, local[:, n-2:n]) for h in previous])
        own = kl.teach(lessons)
        if prior is not None and kl.jo.stamp(own) != prior[t]['own'][0]:
            raise ArithmeticError('different KL reference')
        if pack(own) != pack(heads[0]):
            raise ArithmeticError(f'LE differs from full JO at step {t}')
        if not np.array_equal(heads[1:], reference(lessons, faculty)):
            raise ArithmeticError(f'LE differs from full soft fit at step {t}')
        ledger.cost.update(hard_verified=1, soft_verified=len(faculty),
                           audit_teaching_scores=32*len(faculty))
        tests = []
        if t < 12:
            tests.append(('later', local[:, n:n+2]))
        if exam is not None and t in (2, 12):
            tests.append((f'fixed{t}', exam))
        for phase, block in tests:
            batch = block.reshape(-1, 2048)
            truth = np.arange(8).repeat(block.shape[1])
            current, earlier = [{name: predict(batch, head)[0]
                                 for name, head in zip(ORDER, group, strict=True)}
                                for group in (heads, previous)]
            if not np.array_equal(current['hard'], predict(batch, own)[0]):
                raise ArithmeticError('hard answers differ')
            ledger.cost.update(cumulative_predictions=len(current)*len(batch),
                               la_predictions=len(earlier)*len(batch), audit_predictions=len(batch))
            for mode in kl.MODES:
                answers = {}
                for prefix, mapping in (('', current), ('la_', earlier)):
                    for key in ('self', 'hard', 'sparse', 'mutual'):
                        answers[prefix+key] = mapping[key if key in mapping else f'{mode}/{key}']
                ledger.compare(phase, mode, school, answers, truth, 'sparse', 'self')
                if phase == 'later' and t in (2, 11):
                    ledger.compare(f'later{t}', mode, school, answers, truth, 'sparse', 'self')
    return sizes


def cohort(jobs):
    ledger, storage = study.Ledger(), None
    for args in jobs:
        sizes = evaluate(ledger, *args)
        if storage is None:
            storage = sizes
        if sizes != storage:
            raise ArithmeticError('inconsistent LE storage')
    if ledger.cost['receivers'] != 16:
        raise ValueError('incomplete LE cohort')
    result = ledger.finish()
    del result['competition']
    result['storage'] = [dict(examples=n, single_npz=single, shared_npz=shared, factor=f,
                              moments=b, raw_i16=2*n*2048, portable_head=65548)
                         for single, shared, f, b, n in storage]
    return result


def ks_jobs(originals):
    _, native, foreign = study.ks.build(originals)
    for j in range(16):
        seed = 28300 + j
        order = Random(f'ks-{seed}').sample(range(8), 8)
        a, b = kl.teach(native[j, :, :10])[order], kl.teach(foreign[j])[order]
        yield seed, native[j, :, 10:], dict(all=a, half=np.vstack((a[:4], b[4:])), none=b)


def run(folder, originals=None):
    raw = (Path(folder) / 'kl.json').read_bytes()
    if kl.jo.digest(raw) != study.kq.KL:
        raise ValueError('different KL reference')
    prior = json.loads(raw)['schools']
    train, exam = kl.pools(folder)
    jobs = ((28100+j, local, banks, exam[j, side::2], prior[2*j+side]['stages'])
            for j, examples in enumerate(train)
            for side, local, _, banks in kl.prepare(examples, 28100+j))
    result = dict(schema='vw-cumulative-1', published=0, development=True,
                  kl=study.kq.KL, kk=cohort(jobs))
    if originals is not None:
        result['ks'] = cohort(ks_jobs(originals))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--originals', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists() or args.output.is_symlink():
        raise FileExistsError('LE output exists')
    data = kl.jo.wire(run(args.folder, args.originals)) + b'\n'
    args.output.parent.mkdir(exist_ok=True, parents=True)
    with args.output.open('xb') as out:
        out.write(data)


if __name__ == '__main__':
    main()
