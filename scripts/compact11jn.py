"""Measure compact pair heads on fixed JH classes, schools and source types."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np

import stack11jh as jh
from vibeweights import compact11jn as codec
from vibeweights.specialists11gh import normalized, wire

STARTS = {'uci': 27724, 'fashion': 27732, 'kmnist': 27740}
NAMES = ('stack', 'sum', 'vote', 'review')


def digest(data):
    return sha256(data).hexdigest()


def build(seed, data, beta):
    x, y, exam, _ = data
    slots, pixels, prepared = jh.prepare(seed, data)
    if set(pixels.values()).intersection(map(tuple, exam.tolist())):
        raise ValueError('exam overlap')
    later = [idx for group in slots for idx in group[73:]]
    paid = jh.stack.augment(x[later])
    sign = np.array([[int(k == a)-int(k == b) for a, b in jh.lab.PAIRS] for k in range(10)])
    origins = [row[0] for row in prepared]
    cache = {}
    histories = []
    for j, (origin, first, visits, _) in enumerate(prepared):
        extra = tuple((jh.lab.center(pixels[i], origin), t)
                      for k, t in zip(jh.lab.PAIRS[j], (1, -1), strict=True) for i in slots[k][73:])
        histories.append([(jh.lab.ridge(block), block)
                          for block in (first+visits, first+visits+extra)])
    for mode in range(4):
        rows = []
        for j, history in enumerate(histories):
            offers, _ = jh.jc.previous.perturb(seed, j, mode, prepared)
            key = j, offers
            if key not in cache:
                cache[key] = tuple(jh.direction(jh.jc.previous.capture(own, past, offers), beta)
                                   for own, past in history)
            rows.append(cache[key])
        votes, revised = zip(*rows, strict=True)
        directions = jh.lab.export(tuple(map(normalized, votes)), origins)
        forecast = []

        def lessons(decisions):
            forecast.append(digest(decisions.astype('u1').tobytes()))
            return y[later]

        fitted = jh.fold(directions, paid, lessons, jh.stack.augment(exam))
        summed = jh.stack.product(sign, jh.stack.bank(directions))
        banks = (jh.stack.bank(fitted), summed, jh.stack.bank(jh.lab.export(votes, origins)),
                 jh.stack.bank(jh.lab.export(revised, origins)))
        yield mode, digest(wire(slots)), forecast[0], dict(zip(NAMES, banks, strict=True))


def isolated(packets, exam):
    with TemporaryDirectory() as root:
        path = Path(root)
        shutil.copyfile(codec.__file__, path/'infer.py')
        np.save(path/'exam.npy', exam, allow_pickle=False)
        frames = b''.join(len(p).to_bytes(4, 'little') + p for p in packets)
        return subprocess.check_output(
            [sys.executable, '-I', '-B', '-W', 'error', 'infer.py', str(len(packets))],
            cwd=root, input=frames, timeout=90)


def tally(negative):
    return jh.tally(-negative.astype(np.int64))


def score(scores, truth):
    predicted = scores.argmax(1)
    return dict(hit=int((predicted == truth).sum()),
                errors=np.bincount(truth[truth != predicted], minlength=10).tolist(),
                ties=int(((scores == scores.max(1, keepdims=True)).sum(1) > 1).sum()),
                scores=digest(scores.astype('<i8').tobytes()))


def measure(bank, exam, truth, frames, expected):
    packet = codec.pack(bank)
    if not np.array_equal(codec.unpack(packet), bank):
        raise ArithmeticError('codec drift')
    record = dict(gm=len(jh.stack.head(bank).pack()), packed=len(packet), raw=digest(packet))
    values = codec.direct(exam, bank)
    if len(bank) == 10:
        frames.append(packet)
        expected.append(values.astype('<i8').tobytes())
        return dict(record, **score(values, truth))
    reduced = codec.reduce_votes(bank)
    compressed = codec.pack(reduced)
    restored = codec.unpack(compressed)
    if not np.array_equal(restored, reduced):
        raise ArithmeticError('reduced row drift')
    final, rough, active = codec.selective(exam, restored)
    if not np.array_equal(final, values < 0) or not np.array_equal(final, codec.direct(exam, restored) < 0):
        raise ArithmeticError('changed vote')
    paths = np.asarray([final, rough, active], dtype='u1').tobytes()
    frames.append(compressed)
    expected.append(paths)
    scores, approx = tally(final), tally(rough)
    record.update(score(scores, truth))
    record.update(reduced=len(compressed), head=digest(compressed), paths=digest(paths),
                  refinements=int(active.sum()), rough_flips=int((final != rough).sum()),
                  rough_changes=int((approx.argmax(1) != scores.argmax(1)).sum()),
                  rough_hit=int((approx.argmax(1) == truth).sum()))
    return record


def school(seed, data, beta):
    frames, expected, rows = [], [], []
    for mode, split, late, banks in build(seed, data, beta):
        arms = {k: measure(v, *data[2:], frames, expected) for k, v in banks.items()}
        rows.append(dict(seed=seed, mode=mode, split=split, late=late, arms=arms))
    if isolated(frames, data[2]) != b''.join(expected):
        raise ArithmeticError('isolated reply changed')
    return rows


def run(folder=None):
    if folder is None:
        name, data = 'uci', jh.jc.ink.load(None)
    else:
        import panels11ji
        name, *data = panels11ji.load(folder, 'jn')
    beta, start = jh.jc.frozen(), STARTS[name]
    return dict(version=1, name=name, fit=jh.jc.FIT, size=len(data[-1]),
                rows=[r for seed in range(start, start+8) for r in school(seed, data, beta)])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', nargs='?', type=Path)
    print(json.dumps(run(parser.parse_args().folder), sort_keys=True, separators=(',', ':')))
