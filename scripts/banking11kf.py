"""Registered KC-compatible Banking77 inputs, rectangular JV packages and native deployments."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
from random import Random
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
if __name__ == '__main__':
    sys.path[:0] = [str(HERE), str(HERE.parent/'src')]

from banking11kc import texts, FILES
from vibeweights import deploy11jv as io
from vibeweights import transfer11jv as jv
from vibeweights.unequal11kf import Receiver

KF = runpy.run_path(str(HERE/'unequal11kf.py'))['main']
JV = runpy.run_path(str(HERE/'transfer11jv.py'))['main']
CASES = {'partial':((0, 7), (1, 2, 3, 6, 9, 10, 20, 27, 69)),
         'foreign':((7, 11), (6, 9, 10, 20, 27, 31, 45, 64, 69))}


def invoke(main, *args):
    out = StringIO()
    with redirect_stdout(out):
        code = main(list(map(str, args)))
    if code not in (0, None):
        raise RuntimeError('CLI failed')
    return out.getvalue().strip()


def school(root, seed, train, exam):
    groups = sorted(set(range(5)).union(*(set(g) for case in CASES.values() for g in case)))
    slots = {k: Random(f'kf-{seed}-{k}').sample(range(len(train[k])), 30) for k in groups}
    questions = root/'questions'
    questions.write_bytes(b''.join(io.wire(dict(text=t))+b'\n' for g in exam[:5] for t in g[:16]))

    def lessons(name, start, labels):
        path = root/(name+'.jsonl')
        with path.open('xb') as f:
            for k in labels:
                n = (6+k) if not start else (8+k%3)
                for i in slots[k][start:start+n]:
                    f.write(io.wire(dict(text=train[k][i], label=f'c{k:02}'))+b'\n')
        return path

    def assess(folder, record):
        packet = (folder/'head.jo').read_bytes()
        answers = subprocess.check_output(
            [sys.executable, '-I', '-B', '-W', 'error', io.__file__, folder, questions],
            cwd=root, timeout=120)
        pred = [json.loads(row)['label'] for row in answers.splitlines()]
        labels = [f'c{k:02}' for k in range(5)]
        if len(pred) != 80:
            raise ValueError('incomplete prediction')
        return dict(**record, answers=[labels.index(k) for k in pred],
                    head=io.digest(packet), deploy_bytes=len(packet)+(folder/'labels.json').stat().st_size)

    def deploy(path, method="means"):
        folder = path.with_suffix('.head')
        report = json.loads(invoke(KF, 'compile', path, folder, '--lab-partial'))
        if report.pop('calibration') != method:
            raise ValueError('unexpected calibration')
        return assess(folder, report)

    def control(path):
        folder = path.with_suffix('.control')
        state = Receiver.load(path)
        weights, record = state.project(control=True)
        jv.Receiver(state.names, weights, {}).compile(folder)
        return assess(folder, record)

    local = root/'local'
    source = lessons('local', 0, range(5))
    invoke(KF, 'train', source, local)
    calibrated = root/'calibrated'
    invoke(KF, 'train', source, calibrated, '--regression')
    invoke(JV, 'train', source, root/'baseline')
    invoke(JV, 'compile', root/'baseline', root/'native')
    own = deploy(local)
    for filename in ('head.jo', 'labels.json'):
        if (root/'native'/filename).read_bytes() != (root/'local.head'/filename).read_bytes():
            raise ValueError('different local model')
    cases = {}
    for case, sources in CASES.items():
        packets = {}
        state = local
        for line, start, ids in zip(('A', 'B'), (10, 20), sources, strict=True):
            school_id = case+line
            sender, packet = root/(school_id+'.sender'), root/(school_id+'.jv')
            invoke(JV, 'train', lessons(school_id, start, ids), sender)
            key = invoke(JV, 'export', sender, packet)
            # Class identity stays in the evaluator, outside the learner.
            teacher = jv.Receiver.load(sender)
            order = sorted(range(len(ids)), key=lambda k:teacher.own[k].astype('<i4').tobytes())
            packets[line] = dict(key=key, size=packet.stat().st_size, order=[ids[i] for i in order])
            nxt = root/(school_id+'added')
            invoke(KF, 'add', state, packet, nxt, '--lab-partial')
            state = nxt
        diagnostic = calibrated
        for line in ('A', 'B'):
            nxt = root/(case+line+'reg')
            invoke(KF, 'add', diagnostic, root/(case+line+'.jv'), nxt, '--lab-partial')
            diagnostic = nxt
        heads = {}
        for keep in ('AB', 'A', 'B'):
            target, reg = state, diagnostic
            if len(keep) == 1:
                target = root/(case+keep+'only')
                other = 'B' if keep == 'A' else 'A'
                reg = root/(case+keep+'regonly')
                invoke(KF, 'drop', state, packets[other]['key'], target)
                invoke(KF, 'drop', diagnostic, packets[other]['key'], reg)
                for basis, result in ((local, target), (calibrated, reg)):
                    single = Receiver.load(basis).add(root/(case+keep+'.jv'), lab_partial=True)
                    if Receiver.load(result).data() != single.data():
                        raise ValueError('residual donor after withdrawal')
            heads[keep] = dict(guarded=deploy(target), mutual=control(target),
                               regression=deploy(reg, 'regression'))
        clean = root/(case+'clean')
        invoke(KF, 'drop', target, packets['B']['key'], clean)
        if clean.read_bytes() != local.read_bytes() or deploy(clean) != own:
            raise ValueError('local state differs after withdrawal')
        regclean = root/(case+'regclean')
        invoke(KF, 'drop', reg, packets['B']['key'], regclean)
        clean_report = deploy(regclean, 'regression')
        if (regclean.read_bytes() != calibrated.read_bytes()
                or clean_report != dict(own, cutoff=Receiver.load(calibrated).cutoff)):
            raise ValueError('diagnostic withdrawal differs')
        cases[case] = dict(packets=packets, heads=heads)
    return dict(seed=seed, split=io.digest(io.wire(slots)), local=own, cases=cases)


def run(folder):
    train, exam = texts(folder)
    schools = []
    for seed in range(82000, 82004):
        with TemporaryDirectory() as work:
            schools.append(school(Path(work), seed, train, exam))
        print(f'{seed} OK', file=sys.stderr, flush=True)
    result = dict(schema='vw-banking-kf-1', files=FILES, schools=schools)
    original = json.loads(io.wire(result))
    for item in original['schools']:
        for case in item['cases'].values():
            for pair in case['heads'].values():
                del pair['regression']
    if io.digest(io.wire(original)+b'\n') != 'd464370d728323fcfe2f44f70472f0431cdd6de66a5e2d9c3436b392ac4cb7fa':
        raise ValueError('KF.1–8 changed')
    return result


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('usage: banking11kf.py BANKING_DIRECTORY')
    sys.stdout.buffer.write(io.wire(run(Path(sys.argv[1])))+b'\n')
