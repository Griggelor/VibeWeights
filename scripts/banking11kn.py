"""Reproduce the registered KN school, source revision and withdrawal experiment."""
from pathlib import Path
from random import Random
import json
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np

HERE = Path(__file__).resolve().parent
if __name__ == '__main__':
    sys.path[:0] = [str(HERE), str(HERE.parent/'src')]

from banking11kc import texts, FILES
from banking11kf import CASES
from vibeweights import deploy11jv as io
from vibeweights import transfer11jv as jv
from vibeweights import transfer11kn as kn
from vibeweights import unequal11kf as kf
from vibeweights.intent11jo import unit

STEPS = [('A', ('A',)), ('B', ('A', 'B')), ('C1', ('A', 'B', 'C1')),
         ('C2', ('A', 'B', 'C2')), ('-A', ('B', 'C2')), ('C3', ('B', 'C3')),
         ('-B', ('C3',)), ('-C', ())]


def score(head, answers, used, truth, local):
    gold = np.arange(5).repeat(16)
    pred = np.asarray(answers)
    if pred.shape != gold.shape:
        raise ValueError('incomplete answers')
    before, after = local == gold, pred == gold
    return dict(answers=''.join(map(str, answers)), head=io.digest(io.JO['pack'](head)),
                used=len(used), right=sum(int(truth[key] == i) for i, key in used),
                hits=int(after.sum()), fixed=int((after & ~before).sum()),
                lost=int((before & ~after).sum()))


def school(root, seed, train, exam):
    groups = sorted(set(range(5)).union(*(set(g) for case in CASES.values() for g in case)))
    slots = {k: Random(f'kf-{seed}-{k}').sample(range(len(train[k])), 30) for k in groups}
    questions = root/'queries'
    questions.write_bytes(b''.join(io.wire(dict(text=t))+b'\n' for g in exam[:5] for t in g[:16]))
    x = np.stack([v for v, _ in io.read(questions, training=False)])

    def lessons(name, start, labels):
        path = root/(name+'.jsonl')
        with path.open('xb') as f:
            for k in labels:
                size = 6+k if start == 0 else 8+k % 3
                ids = (sorted(set(range(len(train[k]))) - set(slots[k]))[:size]
                       if start is None else slots[k][start:start+size])
                if len(ids) != size:
                    raise ValueError('insufficient lessons')
                for i in ids:
                    f.write(io.wire(dict(text=train[k][i], label=f'c{k:02}'))+b'\n')
        return path

    path = lessons('local', 0, range(5))
    local = kn.Local.train(path)
    base = kn.Revision.init(local)
    pred = io.JO['predict'](x, local.own)[0]
    cases = {}
    for case, (a, b) in CASES.items():
        packets, truth = {}, {}

        def teach(name, start, ids):
            labels, rows = jv.train(lessons(case+name, start, ids))
            for k, row in zip(labels, rows, strict=True):
                key = io.digest(kf.row_key(row))
                if key in truth:
                    raise ValueError('unexpected identical originals')
                truth[key] = int(k[1:])
            return rows

        first = teach('A', 10, a)
        second = teach('B', 20, b)
        fresh = teach('fresh', None, a)
        offered = dict(A=first, B=second, C1=np.stack([first[0], second[0]]),
                       C2=np.stack([first[0], fresh[0]]), C3=fresh)
        for tag, rows in offered.items():
            package = root/(case+tag+'.jv')
            package.write_bytes(jv.source(rows))
            packets[tag] = package
        states = []
        current = base
        for index, (operation, keep) in enumerate(STEPS):
            line = operation.strip('-')[0]
            prior = current.status().get(line, {'token': 'new'})['token']
            if operation.startswith('-'):
                current = current.drop(line, prior)
            else:
                current = current.put(line, prior, packets[operation], lab_partial=True)
            revision = root/(case+str(index)+'.revision')
            current.save(revision)
            current = kn.Revision.load(revision)
            live = {k: v['content'] for k, v in current.status().items() if k != 'local' and v['content']}
            if live != {tag[0]: jv.identity(offered[tag]) for tag in keep}:
                raise ValueError('wrong active state')
            other = kn.Revision.init(kn.Local.train(path))
            for tag in reversed(keep):
                other = other.put(tag[0], 'new', packets[tag], lab_partial=True)
            folder = root/(case+str(index)+'.head')
            clean = root/(case+str(index)+'.clean')
            report = current.compile(local, folder, lab_partial=True)
            reference = other.compile(kn.Local.train(path), clean, lab_partial=True)
            if (report != reference or any((folder/f).read_bytes() != (clean/f).read_bytes()
                                           for f in ('head.jo', 'labels.json'))):
                raise ValueError('rebuild mismatch')
            answers = subprocess.check_output(
                [sys.executable, '-I', '-B', '-W', 'error', io.__file__, folder, questions],
                cwd=root, timeout=60)
            if answers != io.predict(clean, questions):
                raise ValueError('isolated deployment mismatch')
            decisions = [local.names.index(json.loads(row)['label']) for row in answers.splitlines()]
            used = [(p['target'], p['row']) for p in report['proposals'] if p['quarters']]
            effective = score(io.load(folder)[0], decisions, used, truth, pred)
            if index == 2 and effective != states[1]['direct']:
                raise ValueError('repackaging changed the outcome')
            if not keep and not np.array_equal(io.load(folder)[0], local.own):
                raise ValueError('residual transfer after withdrawal')
            item = dict(step=operation, audit=report, direct=effective)
            if index == 1:
                controls = {}
                for name in ('guarded', 'regression', 'mutual'):
                    receiver = kf.Receiver.train(path, regression=name == 'regression')
                    for tag in keep:
                        receiver = receiver.add(packets[tag], lab_partial=True)
                    head, log = receiver.project(control=name == 'mutual')
                    links = [(i, io.digest(kf.row_key(receiver.sources[key][j])))
                             for key, ids in log['links'].items() for i, j in enumerate(ids) if j >= 0]
                    controls[name] = score(head, io.JO['predict'](x, head)[0], links, truth, pred)
                rows = {io.digest(kf.row_key(row)): row for tag in keep for row in offered[tag]}
                for name, strength in [('quarter', 1), ('half', 2), ('union', 4)]:
                    head, links = local.own.copy(), []
                    for entry in report['proposals']:
                        i, key = entry['target'], entry['row']
                        head[i] = unit((4*head[i]+strength*rows[key])[None])[0]
                        links.append((i, key))
                    controls[name] = score(head, io.JO['predict'](x, head)[0], links, truth, pred)
                item['controls'] = controls
            states.append(item)
        cases[case] = dict(packets={k: dict(key=jv.identity(v), size=packets[k].stat().st_size)
                                    for k, v in offered.items()}, states=states)
    return dict(seed=seed, split=io.digest(io.wire(slots)), cases=cases,
                local=score(local.own, pred, [], {}, pred))


def run(folder):
    train, exam = texts(folder)
    schools = []
    for seed in range(82000, 82004):
        with TemporaryDirectory() as work:
            schools.append(school(Path(work), seed, train, exam))
        print(f'{seed} OK', file=sys.stderr, flush=True)
    return dict(schema='vw-banking-kn-1', files=FILES, schools=schools)


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('usage: banking11kn.py BANKING_DIRECTORY')
    sys.stdout.buffer.write(io.wire(run(Path(sys.argv[1])))+b'\n')
