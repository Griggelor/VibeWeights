"""Blind selective R2 experiment. Extraction never consumes answers or exams."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from random import Random
from time import perf_counter

if __package__:
    from . import ask11ek as ek, lesson11ek
else:
    import ask11ek as ek, lesson11ek
from vibeweights.inquiry11ek import Inquiry, priorities
from vibeweights.world11eh import tokens

EXTRA = ('subset','permuted','uniform')


def inventory(seed, offers):
    actor = Inquiry(seed, offers, confirm=True)
    anchors = {w for w, _, n in actor.initial.weights if n >= 2}
    ranked = sorted((-u/sum(actor.cost(q)), q.item) for q, u in actor._options(None)
                    if q.kind != 'scene')
    chosen = tuple(sorted(w for _, w in ranked[:(len(ranked)+3)//4]))
    full = tuple(sorted(set(actor.words).union(*(tokens(s) for s, _ in seed))))
    return actor.words, full, tuple(sorted(anchors.union(chosen))), chosen


def extract(root, front, mode, reader=None):
    if any((root/name).exists() for name in ('exam.json', 'teacher.json')):
        raise ValueError('isolate public pool first')
    if reader is None:
        from slim11eg3 import extract as reader
    seed, offers = ek.public(root)
    words, full, part, chosen = inventory(seed, offers)
    if mode not in ('part','full'):
        raise ValueError('expected extraction mode')
    selected = part if mode == 'part' else full
    matrix, trace = reader(front, selected)
    raw = priorities(seed, selected, matrix)
    relevant = chosen if mode == 'part' else words
    scores = {w:raw[w] for w in relevant}
    ek.save(root/(mode+'.json'), dict(scores=scores, trace=trace,
            pool=sha256(ek.packed([seed, offers])).hexdigest()))


def combine(root, front):
    if front.exists() or any((root/name).exists() for name in ('exam.json','teacher.json')):
        raise ValueError('expected detached stage')
    seed, offers = ek.public(root)
    digest = sha256(ek.packed([seed, offers])).hexdigest()
    words, full, part, chosen = inventory(seed, offers)
    hints = dict(pool=digest, trace={})
    for mode, keys, selected in (('part',chosen,part),('full',words,full)):
        d = json.loads((root/(mode+'.json')).read_bytes())
        trace, scores = d['trace'], d['scores']
        if (not keys or d['pool'] != digest or set(scores) != set(keys) or
                trace['words'] != sha256('\n'.join(selected).encode('ascii')).hexdigest()
                or trace['calls'] != len(selected)
                or any(type(s) is not int or not 0 <= s <= 2000 for s in scores.values())):
            raise ValueError('changed extraction')
        hints['trace'][mode] = trace
        order = list(keys)
        Random(11051).shuffle(order)
        blank = dict.fromkeys(words, 0)
        if mode == 'part':
            hints['subset'] = blank | scores
            hints['uniform'] = blank | dict.fromkeys(keys, round(sum(scores.values())/len(keys)))
            hints['trace']['selected'] = len(keys)
        else:
            hints['native'] = scores
        hints['permuted' if mode == 'part' else 'shuffled'] = blank | {
            k:scores[j] for k,j in zip(keys, order, strict=True)}
    ek.save(root/'hint.json', hints)
    for name in ('part','full'):
        (root/(name+'.json')).unlink()


def assess(root, front, host):
    report = ek.evaluate(root, front, host)
    trace = report['donor']
    reduced = trace['part']['bytes_read'] < trace['full']['bytes_read']
    for arms in report['budgets'].values():
        candidate = arms['subset']['stats']
        win = all(candidate['cost'] < arms[k]['stats']['cost']
                  for k in ('confirmed', 'permuted', 'uniform'))
        safe = not (candidate['wrong'] or candidate['false'] or candidate['old_missed'])
        arms['subset']['passes'] = (reduced and safe and win and
                                    candidate['cost'] <= arms['native']['stats']['cost'])
    return report


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('stage', choices=('split','full','part','combine','train','run','replay'))
    p.add_argument('--out', required=True, type=Path)
    p.add_argument('--front', required=True, type=Path)
    p.add_argument('--host', type=Path)
    args = p.parse_args()
    root, front, mode = args.out, args.front, args.stage
    if mode == 'split':
        root.mkdir(exist_ok=False)
        views = lesson11ek.split(Path(__file__).parent, 'fresh')
        for k, view in zip(('pool','teacher','exam'), views, strict=True):
            ek.save(root/(k+'.json'), view)
    elif mode in ('part','full'):
        now = perf_counter()
        extract(root, front, mode)
        print('EYTIME', mode, perf_counter()-now)
    elif mode == 'combine':
        combine(root, front)
    elif mode == 'train':
        ek.train(root, front, True, True, extra=EXTRA)
    else:
        raw = ek.packed(assess(root, front, args.host))+b'\n'
        path = root/'inquiry.json'
        if mode == 'run':
            with path.open('xb') as f:
                f.write(raw)
        elif path.read_bytes() != raw:
            raise ArithmeticError('changed evaluation')
        print('EYFILE', sha256(raw).hexdigest(), len(raw))
