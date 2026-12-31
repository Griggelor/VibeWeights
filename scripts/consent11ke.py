"""Measure whether a third candidate can safely intervene at unchanged transfer cost."""
from argparse import ArgumentParser
import json
from pathlib import Path
from random import Random
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np

import experts11jg as base
from experts11jg import digest
from vibeweights import experts11jg as jg, portable11jg as wire
from vibeweights import purchase11jr as jr, duels11kb as kb, consent11ke as ke

FIRST = dict(uci=28024, fashion=28032, kmnist=28040)


def panel(source):
    name, x, y, images, labels = source
    ids = sorted(i for k in range(10) for i in np.flatnonzero(labels == k)[900:1000])
    if len(ids) != 1000:
        raise ValueError('incomplete KE panel')
    return name, *(a.astype('i8') for a in (x, y, images[ids], labels[ids]))


def isolated(heads, exam):
    with TemporaryDirectory() as root:
        path = Path(root)
        for module in (wire, ke):
            shutil.copyfile(module.__file__, path/Path(module.__file__).name)
        np.save(path/'exam.npy', exam, allow_pickle=False)
        frames = b''.join(len(data).to_bytes(4, 'little') + data for data in heads)
        raw = subprocess.check_output(
            [sys.executable, '-I', '-B', '-W', 'error', 'consent11ke.py', str(len(heads))],
            cwd=root, input=frames, timeout=90)
    result = np.frombuffer(raw, np.uint8).reshape(len(heads), len(exam), len(ke.NAMES))
    for head, trace in zip(heads, result, strict=True):
        if not np.array_equal(trace, ke.apply(head, exam)):
            raise ArithmeticError('isolated classifier differs')
    return result


def calibrate(own, receiver, images, feedback):
    neutral = ke.encode(own, receiver.offers, (0, 0))
    options = ke.options(neutral, images)
    committed = digest(options.tobytes())
    labels = feedback(committed)
    selected, hits = ke.choose(options, labels)
    return selected, dict(hits=hits, selected=selected, commitment=committed,
                          dots=options.shape[0]*10*(1+len(receiver.offers)),
                          comparisons=options.shape[0]*10)


def metrics(head, trace, reference, truth, slots):
    if not np.array_equal(trace[:, :4], reference[:, [0, 4, 6, 8]]):
        raise ArithmeticError('KB controls differ')
    local, two, three = (trace[:, k] == truth for k in range(3))
    count = lambda x: int(np.count_nonzero(x))
    totals = {}
    for key, pred in zip(ke.NAMES, trace.T, strict=True):
        good = pred == truth
        totals[key] = dict(hit=count(good), gain=count(good & ~local), loss=count(~good & local),
                           plus=count(good & ~two), minus=count(~good & two),
                           saved=count(good & ~three), missed=count(~good & three),
                           changes=count(pred != trace[:, 1]))
    return dict(head=digest(head), trace=digest(trace.tobytes()), bytes=len(head),
                dots=len(trace)*10*(1+slots), arms=totals)


def school(seed, x, y, exam, truth):
    indices = [Random(f'ke-{seed}-{k}').sample(np.flatnonzero(y == k).tolist(), 83)
               for k in range(10)]
    block = x[indices]
    if len(set(map(bytes, np.vstack((block.reshape(830, -1), exam))))) != 830+len(exam):
        raise ValueError('duplicate split')

    def part(lo, hi):
        return block[:, lo:hi].reshape(-1, x.shape[1]), np.repeat(np.arange(10), hi-lo)

    early, confusion = jg.observe(part(54, 57), part(57, 77))
    tasks = jr.rankings(seed, confusion)['ranked'][:10]
    own = jg.local(*part(54, 77))
    query = wire.encode(b'JG1Q', x.shape[1], tasks)
    offers = tuple(jg.teach(query, group) for group in (block[:, :24], block[:, 24:48]))
    receiver = jg.Receiver(query, offers)
    cost = 2*len(query)+sum(map(len, offers))
    if cost != 160+10*(12+8*(x.shape[1]+1)):
        raise ArithmeticError('transfer cost mismatch')
    record = dict(seed=seed, early=digest(early.tobytes()), tasks=tasks, cost=cost, uses=960,
                  packets=[digest(data) for data in (query, *offers)])
    later, labels = part(77, 83)
    selected, record['fit'] = calibrate(own, receiver, later, lambda _: labels)
    revised = jg.local(*part(54, 83))
    one = receiver.without(0)
    updated, record['refit'] = calibrate(own, one, later, lambda _: labels)
    single = ke.encode(revised, one.offers, updated)
    if single != ke.encode(revised, (offers[1],), updated):
        raise ArithmeticError('wrong survivor')
    empty = one.without(0)
    fallback = empty.fuse(revised)[0]
    if fallback != wire.encode(b'JG1D', x.shape[1], (), revised):
        raise ArithmeticError('residual specialist')
    heads = dict(before=ke.encode(own, offers, selected), after=ke.encode(revised, offers, selected),
                 single=single, none=fallback)
    for (name, head), route, source in zip(heads.items(), isolated(heads.values(), exam),
                                            (receiver, receiver, one, empty), strict=True):
        compact = source.fuse(own if name == 'before' else revised)[0]
        record[name] = metrics(head, route, kb.duel(compact, exam), truth, len(source.offers))
        record[name]['kb_bytes'] = len(compact)
    return record


def run(folder=None):
    if folder is None:
        name, data = 'uci', base.load(None)
    else:
        import panels11ji
        name, *data = panel(panels11ji.inputs(folder))
    start = FIRST[name]
    return dict(name=name, version=1, size=len(data[-1]),
                panel=digest(data[2].astype('u1').tobytes()+data[3].astype('u1').tobytes()),
                schools=[school(i, *data) for i in range(start, start+8)])


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path, nargs='?')
    print(json.dumps(run(parser.parse_args().folder), sort_keys=True, separators=(',', ':')))
