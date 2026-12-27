"""Evaluate the frozen EG3 projection on an externally authored context reserve."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter

import numpy as np

import contexts11eh as eh
from contextmore11eh2 import NEW, NEUTRAL
from measure11eg import timing
from vibeweights.axis11eh3 import Axis
from vibeweights.tensor11cn import parse_json

PROBES = Path(__file__).with_name('probes11eh3.json')
PREVIOUS = dict(old=eh.cases(eh.data.RESERVE, eh.data.OPEN), more=eh.cases(NEW, NEUTRAL))
LESSONS = eh.labelled(eh.data.TRAIN)


def vocabulary():
    probes = json.loads(PROBES.read_bytes())
    if len(probes) != 40 or sorted(set(probes)) != probes:
        raise ValueError('incomplete vocabulary')
    other = [t for group in PREVIOUS.values() for t, _ in group]
    return tuple(sorted(set(' '.join(probes+other+[t for t, _ in LESSONS]).split())))


def compile_all(words, inputs):
    grams = []
    for word in words:
        s = '^'+word+'$'
        grams.append(Counter(s[i:i+n] for n in (2, 3) for i in range(len(s)+1-n)))
    keys = sorted(set().union(*grams))
    spelling = [[row[k] for k in keys] for row in grams]
    seen = set(' '.join(t for t, _ in LESSONS).split())
    ids = [i for i, word in enumerate(words) if word not in seen]
    rng = np.random.default_rng(1160)
    shuffled = inputs.copy()
    shuffled[ids] = inputs[rng.permutation(ids)]
    arms = dict(native=inputs, spelling=spelling, shuffled=shuffled,
                random=rng.standard_normal(inputs.shape))
    return {k: Axis.fit(LESSONS, words, m) for k, m in arms.items()}


def prepare(root, front):
    from slim11eg3 import extract
    start = perf_counter()
    words = vocabulary()
    matrix, trace = extract(front, words)
    timing('native', start)
    start = perf_counter()
    pins = {}
    for key, axis in compile_all(words, matrix).items():
        raw = axis.pack()
        with (root/(key+'.axis')).open('xb') as f:
            f.write(raw)
        pins[key] = sha256(raw).hexdigest()
    with (root/'transfer.eh3').open('x') as out:
        json.dump(dict(trace=trace, pins=pins), out, sort_keys=True)
    timing('compile', start)


def assess(axes, trials):
    native = axes['native']
    base, good, bad = eh.decisions(native.router, trials, 'two')
    arms = dict(base=base, none=eh.decisions(native.router, trials, 'none')[0])
    options = dict(veto=(1001, 60), low=(80, 40), high=(160, 80))
    for k in (*axes, *options):
        selected = [axes.get(k, native).route(t, *options.get(k, ())) for t, _ in trials]
        values, paths = zip(*selected)
        totals, right, wrong = eh.du.lab.score([v for _, v in trials], values)
        arms[k] = dict(totals, pin=eh.du.lab.digest(values), paths=dict(Counter(paths)),
                       gained=len(right-good), lost=len(good-right), new_errors=len(wrong-bad))
    return arms


def study(root, front):
    if front.exists():
        raise ValueError('donor still present')
    from reserve11eh3 import BLIND, OPEN
    trials = eh.cases(BLIND, OPEN)
    if sorted(t for t, _ in trials) != json.loads(PROBES.read_bytes()):
        raise ValueError('changed reserve')
    meta = parse_json((root/'transfer.eh3').read_bytes())
    book = eh.school()
    axes = {}
    for key in ('native', 'spelling', 'shuffled', 'random'):
        raw = (root/(key+'.axis')).read_bytes()
        axes[key] = Axis.unpack(book.router, raw, meta['pins'][key])
    groups = {k: assess(axes, rows) for k, rows in dict(PREVIOUS, blind=trials).items()}
    test = groups['blind']
    win = test['native']['cost'] < min(test[k]['cost'] for k in
                                      ('none', 'base', 'veto', 'random', 'shuffled', 'spelling'))
    retained = all(not (g['native']['lost'] or g['native']['new_errors']) for g in groups.values())
    safe = not (test['native']['wrong'] or test['native']['false'])
    host = eh.host(root, book, trials, 'native', axis=axes['native'])
    if host['right'] != 192*test['native']['right']:
        raise ArithmeticError('selected worlds did not reach the recipient')
    return dict(schema='vw-eh3-1', published=0, donor_removed=True,
                groups=groups, success=win and retained and safe, host=host,
                size=len(axes['native'].pack()), units=len(axes['native'].scores),
                meta=dict(pins=meta['pins'], trace={k: v for k, v in meta['trace'].items()
                                                   if k != 'pieces'}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('extract', 'run', 'replay'))
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('--front', required=True, type=Path)
    args = parser.parse_args()
    if args.stage == 'extract':
        prepare(args.out, args.front)
    else:
        eh.du.lab.emit(args.out/'axis.json', study(args.out, args.front), args.stage == 'replay')
