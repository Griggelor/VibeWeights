"""Measure admitted updates separately from forced BW comparisons."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from statistics import median
import subprocess
import sys
import tempfile
from time import process_time_ns

import numpy as np
import team11bw as bw
from vibeweights.dispatch11bx import Dispatch
from vibeweights.journal11bx import Journal
from vibeweights.routing11bt import bind
from vibeweights.sensor11bm import Sensor
from vibeweights.team11bw import Team

lab = bw.lab
CHECK = [21, 22, 24, 25, 27, 28]
MARKERS = (b'fixed-core', b'local-profile')


def review_examples(x, voices, reserve):
    def cases(voice):
        return x[voice][:, CHECK].reshape(60, 480)
    return cases(voices[0]), np.eye(10).repeat(6, axis=0), np.vstack((reserve, cases(voices[1])))


def packet(member, *, negative=False):
    head, rules = member
    detector = rules['full']
    if negative:
        a, b, w, d = head.expert.weights
        reader = Sensor((a, b, np.roll(w, 1, axis=1), np.roll(d, 1)))
        head = lab.Specialist(head.base, reader, head.gate)
    p = lab.Population(head.base)
    key = p.add(head)
    if negative:
        detector = bind('full', p.encode(), detector[5:-32])
    return lab.export_head(p, key), detector


def recover(path, state, accepted):
    # Load only the journal and the reader in a new interpreter. No donor.
    code = """
import sys
sys.path.insert(0,sys.argv[1])
from vibeweights.journal11bx import Journal
from vibeweights.dispatch11bx import Dispatch
import numpy as np
db=Journal(sys.argv[2])
s=db.read()
if s.token!=sys.argv[3]:
    raise ValueError('stale restart')
x=np.frombuffer(sys.stdin.buffer.read(),'<f8').reshape(-1,480)
y,o=Dispatch(s.team).predict(x)
sys.stdout.buffer.write(y.tobytes()+o.tobytes())
if sys.argv[4]=='yes':
    s=db.revert('A',2,s.token)
sys.stdout.buffer.write(s.team)
"""
    def run(x, expected):
        r = subprocess.run([sys.executable, '-IB', '-c', code,
                            str(Path(__file__).resolve().parents[1]/'src'), str(path),
                            state.token, 'yes' if accepted else 'no'],
                           input=x.astype('<f8').tobytes(), capture_output=True, timeout=30, check=True)
        if r.stderr or r.stdout != expected:
            raise AssertionError('restart, prediction or selective rollback drift')
    return run


def paired(blob, x, policy=True):
    ref = Team(blob).predict(x, next_allowed=policy)
    actual = Dispatch(blob).predict(x, next_allowed=policy)
    for a, b in zip(ref, actual, strict=True):
        if a.shape != b.shape or a.dtype != b.dtype or a.tobytes() != b.tobytes():
            raise AssertionError(('reader drift', float(np.max(np.abs(a-b)))))
    return actual


def benchmark(blob, x):
    readers = dict(bo=Team(blob).group, bw=Team(blob), bx=Dispatch(blob))
    times = {k: [] for k in readers}
    names = list(readers)
    for model in readers.values():
        model.predict(x)
    for i in range(6):
        order = names[i % 3:] + names[:i % 3]
        for name in order if i < 3 else reversed(order):
            start = process_time_ns()
            readers[name].predict(x)
            times[name].append(process_time_ns()-start)
    return {k: median(v) for k, v in times.items()}


def line(x, old, seed, reference):
    rng = np.random.default_rng(seed)
    voices = rng.permutation(sorted(set(range(6))-set(old))).tolist()
    reserve = rng.permutation(lab.samples(x, old, 30, 40)[0])[:250]
    root = lab.founder(lab.samples(x, old, 0, 30), seed, rng)
    base = lab.Population.decode(root).base
    first, revised = bw.heads(x, base, reserve, voices[0], upgrade=True)
    prior, = bw.heads(x, base, reserve, voices[1])
    own = review_examples(x, voices, reserve)
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)/'journal.sqlite'
        db = Journal.create(path, root, core=MARKERS[0], profile=MARKERS[1])
        a1 = db.enroll('A', *packet(first), 'initial', db.read().token)
        ac = db.enroll('C', *packet(prior), 'independent-c', a1.token)
        bad = ac.offer('A', *packet(revised, negative=True), 'wrong')
        unchanged, veto = db.consider(bad, *own)
        if unchanged != ac or veto['accept']:
            raise AssertionError('negative control admitted')
        offer = ac.offer('A', *packet(revised), 'donor')
        active, result = db.consider(offer, *own)
        if (active == ac) == result['accept']:
            raise AssertionError('decision was not applied')
        # B is first observed here, when the admission can no longer change.
        unseen, gold = lab.samples(x, [voices[2]], 30, 50)
        untrained = paired(active.team, unseen)[0].argmax(1) == gold
        correct = base.scores(unseen).argmax(1) == gold
        later, = bw.heads(x, base, reserve, voices[2])
        final = db.enroll('B', *packet(later), 'independent-b', active.token)
        control = bw.build(root, [first, prior, later])[1]['team']
        forced = bw.build(root, [revised, prior, later])[1]['team']
        if (seed != reference['seed'] or sha256(forced).hexdigest() != reference['end']['sha256']
                or sha256(control).hexdigest() != reference['restored']
                or final.team != (forced if result['accept'] else control)):
            raise AssertionError('BW lineage mismatch')
        a, b = lab.samples(x, old, 40, 50), lab.samples(x, voices, 30, 50)
        order = rng.permutation(900)
        exam = np.vstack((a[0], b[0]))[order]
        labels = np.r_[a[1], b[1]][order]
        masks = {'old': order < 300, 'A': (order >= 300) & (order < 500),
                 'C': (order >= 500) & (order < 700), 'B': order >= 700}
        before = paired(control, exam)[0].argmax(1) == labels
        after = paired(forced, exam)[0].argmax(1) == labels
        paired(forced, exam, False)
        pred, owner = paired(final.team, exam)
        current = pred.argmax(1) == labels
        recover(path, final, result['accept'])(exam, pred.tobytes()+owner.tobytes()+control)
        if db.read().team != control or db.markers() != MARKERS:
            raise AssertionError('restored journal drift')
        disk = path.stat().st_size
    def counts(mask):
        return [int((mask & event).sum()) for event in
                (before, after, current, current & ~before, ~current & before)]
    return dict(seed=seed, old=old, voices=voices, review=result, negative=veto,
                losses_before_B=int((correct & ~untrained).sum()),
                outcome={k: counts(v) for k, v in masks.items()},
                active_sha256=sha256(final.team).hexdigest(), restored=sha256(control).hexdigest(),
                journal_bytes=disk, median_cpu_ns=benchmark(forced, exam))


def summary(rows, start):
    if [(r['seed'], tuple(r['old'])) for r in rows] != [(start+i, v) for i, v in enumerate(lab.SPLITS)]:
        raise ValueError('missing or duplicate split')
    counts = {k: np.sum([r['outcome'][k] for r in rows], axis=0).tolist() for k in ('old','A','C','B')}
    ns = {k: median(r['median_cpu_ns'][k] for r in rows) for k in ('bo','bw','bx')}
    return dict(accepted=sum(r['review']['accept'] for r in rows), counts=counts,
                losses_before_B=sum(r['losses_before_B'] for r in rows), median_cpu_ns=ns,
                speed_target=ns['bw'] >= 2*ns['bx'], rows=rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--data', type=Path, default=Path('data'))
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    x, _ = lab.bn.material(args.data)
    anchors = json.loads(Path('docs/evidence/pt11/team11bw/team.json').read_text())['results']
    results = {}
    for start in bw.SEEDS:
        rows = [line(x, old, start+i, anchors[str(start)]['rows'][i])
                for i, old in enumerate(lab.SPLITS)]
        results[start] = summary(rows, start)
        print(start, {k: v for k, v in results[start].items() if k != 'rows'}, flush=True)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open('x') as out:
        json.dump(results, out, separators=(',', ':'), allow_nan=False)
        out.write('\n')


if __name__ == '__main__':
    main()
