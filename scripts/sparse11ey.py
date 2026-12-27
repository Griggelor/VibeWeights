"""Blind selective R2 experiment. Extraction never consumes answers or exams."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import re
from time import perf_counter

if __package__:
    from . import ask11ek as ek, lesson11ek
else:
    import ask11ek as ek, lesson11ek
from vibeweights.native11cr import R2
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
        if __package__:
            from .slim11eg3 import extract as reader
        else:
            from slim11eg3 import extract as reader
    seed, offers = ek.public(root)
    words, full, part, chosen = inventory(seed, offers)
    if mode not in ('part','full'):
        raise ValueError('expected extraction mode')
    selected = part if mode == 'part' else full
    matrix, trace = reader(front, selected)
    _check_trace(trace, selected)
    if (matrix.shape != (len(selected), 2048) or
            trace['inputs'] != sha256(matrix.astype('<f8', copy=False).tobytes()).hexdigest()):
        raise ValueError('inconsistent W8 input matrix')
    raw = priorities(seed, selected, matrix)
    relevant = chosen if mode == 'part' else words
    scores = {w:raw[w] for w in relevant}
    record = dict(scores=scores, trace=trace, pool=sha256(ek.packed([seed, offers])).hexdigest())
    ek.save(root/(mode+'.json'), record)
    _pin(root, mode, ek.packed(record)+b'\n')


def _pin(root, name, raw):
    # Local receipts detect accidental changes between processes. The runner
    # must protect them separately against deliberate replacement.
    with (root/(name+'.sha256')).open('xb') as f:
        f.write(sha256(raw).hexdigest().encode('ascii'))


def _verify(root, name, raw):
    path = root/(name+'.sha256')
    if not path.is_file() or path.read_bytes() != sha256(raw).hexdigest().encode('ascii'):
        raise ValueError('changed '+name+' receipt')


def _check_trace(trace, selected):
    # Pinned R2 uses a single prefix token, 512 U32 codes and two
    # groups of 32 BF16 metadata values per embedding row.
    row_bytes = 512*4 + 2*32*2
    counts = ('calls', 'tokens', 'rows', 'bytes_read', 'hashed_bytes',
              'tokenizer_bytes', 'verified_bytes')
    if (type(trace) is not dict or trace.get('revision') != R2
            or trace.get('prefix') != 'The' or trace.get('pooling') != 'suffix-mean'
            or any(type(trace.get(k)) is not int or trace[k] <= 0 for k in counts)
            or any(type(trace.get(k)) is not str or not re.fullmatch('[a-f0-9]{64}', trace[k])
                   for k in ('words', 'inputs'))
            or type(trace.get('pieces')) is not list or len(trace['pieces']) != trace['calls']
            or any(type(n) is not int or n < 1 for n in trace['pieces'])
            or trace['tokens'] != trace['calls'] + sum(trace['pieces'])
            or trace['rows'] > sum(trace['pieces'])
            or trace['bytes_read'] != row_bytes * trace['rows']
            or trace['bytes_read'] > trace['hashed_bytes']
            or trace['verified_bytes'] != trace['hashed_bytes'] + trace['tokenizer_bytes']
            or trace['calls'] != len(selected)
            or trace['words'] != sha256('\n'.join(selected).encode('ascii')).hexdigest()):
        raise ValueError('invalid R2 read accounting')


def _assemble(root, seed, offers):
    digest = sha256(ek.packed([seed, offers])).hexdigest()
    words, full, part, chosen = inventory(seed, offers)
    hints = dict(pool=digest, trace={})
    for mode, keys, selected in (('part',chosen,part),('full',words,full)):
        raw = (root/(mode+'.json')).read_bytes()
        _verify(root, mode, raw)
        d = json.loads(raw)
        trace, scores = d.get('trace'), d.get('scores')
        _check_trace(trace, selected)
        if (not keys or d.get('pool') != digest or type(scores) is not dict or set(scores) != set(keys)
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
    small, large = hints['trace']['part'], hints['trace']['full']
    if (small['rows'] > large['rows']
            or any(small[k] != large[k] for k in ('hashed_bytes', 'tokenizer_bytes'))
            or dict(zip(part, small['pieces'], strict=True)) != {
                w: n for w, n in zip(full, large['pieces'], strict=True) if w in part}):
        raise ValueError('inconsistent partial and full reads')
    return hints


def combine(root, front):
    if front.exists() or any((root/name).exists() for name in ('exam.json','teacher.json')):
        raise ValueError('expected detached stage')
    hints = _assemble(root, *ek.public(root))
    ek.save(root/'hint.json', hints)
    _pin(root, 'trace', ek.packed(hints['trace']))


def _validate(root, seed, offers, raw_hints):
    expected = _assemble(root, seed, offers)
    _verify(root, 'trace', ek.packed(expected['trace']))
    if raw_hints != ek.packed(expected)+b'\n':
        raise ValueError('changed selective priorities or controls')
    for name in ('part', 'full'):
        (root/(name+'.json')).unlink()


def train(root, front):
    ek.train(root, front, True, True, extra=EXTRA, validate=_validate)


def assess(root, front, host):
    report = ek.evaluate(root, front, host)
    trace = report['donor']
    _verify(root, 'trace', ek.packed(trace))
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
        train(root, front)
    else:
        raw = ek.packed(assess(root, front, args.host))+b'\n'
        path = root/'inquiry.json'
        if mode == 'run':
            with path.open('xb') as f:
                f.write(raw)
        elif path.read_bytes() != raw:
            raise ArithmeticError('changed evaluation')
        print('EYFILE', sha256(raw).hexdigest(), len(raw))
