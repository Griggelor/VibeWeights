"""Measure learning from earlier disagreement at equal specialist purchase cost."""
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np

import consent11ke as study
from vibeweights import benefit11kp as kp, experts11jg as jg, portable11jg as wire


START = dict(uci=28200, fashion=28208, kmnist=28216)


def stamp(raw):
    return sha256(raw).hexdigest()


def isolated(packets, exam):
    with TemporaryDirectory() as root:
        path = Path(root)
        lib = path/'deployed'
        lib.mkdir()
        (lib/'__init__.py').touch()
        for module in (wire, kp.ke):
            shutil.copyfile(module.__file__, lib/Path(module.__file__).name)
        shutil.copyfile(kp.__file__, path/'apply.py')
        np.save(path/'exam.npy', exam, allow_pickle=False)
        frames = b''.join(len(data).to_bytes(4, 'little') + data for data in packets)
        raw = subprocess.check_output(
            [sys.executable, '-I', '-B', '-W', 'error', 'apply.py', str(len(packets))],
            cwd=root, input=frames, timeout=90)
    result = np.frombuffer(raw, np.uint8).reshape(len(packets), len(exam), len(kp.NAMES))
    for head, trace in zip(packets, result, strict=True):
        if not np.array_equal(trace, kp.apply(head, exam)):
            raise ArithmeticError('KP isolated classifier differs')
    return result


def metrics(trace, labels):
    stats = {}
    local, agree = trace[:, 0], trace[:, 3]
    for key, pred in zip(kp.NAMES, trace.T, strict=True):
        hit = pred == labels
        masks = [hit, hit & (local != labels), ~hit & (local == labels),
                 hit & (agree != labels), ~hit & (agree == labels), pred != agree]
        stats[key] = [int(x.sum()) for x in masks]
    return dict(trace=stamp(trace.tobytes()), arms=stats)


def sample(name, seed, y):
    drawn = []
    for k in range(10):
        ids = np.flatnonzero(y == k).tolist()
        anchor = seed if name == 'uci' else START[name]
        count = 95 if name == 'uci' else 760
        batch = Random(f'kp-{anchor}-{k}').sample(ids, count)
        offset = 95*(seed-anchor)
        drawn.append(batch[offset:offset+95])
    return drawn


def school(name, seed, x, y, exam, truth):
    block = x[sample(name, seed, y)]
    if len(set(map(bytes, np.vstack((block.reshape(950, -1), exam))))) != 950+len(exam):
        raise ValueError('repeated KP image')

    def part(lo, hi):
        return block[:, lo:hi].reshape(-1, x.shape[1]), np.repeat(np.arange(10), hi-lo)

    early, confusion = jg.observe(part(48, 51), part(51, 71))
    tasks = study.jr.rankings(seed, confusion)['ranked'][:10]
    query = wire.encode(b'JG1Q', x.shape[1], tasks)
    offers = tuple(jg.teach(query, group) for group in (block[:, :24], block[:, 24:48]))
    both = jg.Receiver(query, offers)
    single = both.without(0)
    empty = single.without(0)
    cost = 2*len(query)+sum(map(len, offers))
    record = dict(seed=seed, early=stamp(early.tobytes()), tasks=tasks, transfer=cost,
                  packets=list(map(stamp, (query, *offers))), uses=960, lessons=[], refit=[])
    initial = jg.local(*part(48, 71))
    heads = {'before': (both, kp.EMPTY, initial)}
    for path, target in [('lessons', both), ('refit', single)]:
        counts = kp.EMPTY
        own = initial
        for start in range(71, 95, 4):
            batch, labels = part(start, start+4)
            packet = kp.encode(own, target.offers, counts)
            counts, trace, signature = kp.teach(packet, batch, counts, lambda _: labels)
            record[path].append(dict(commit=signature, counts=counts, masks=list(packet[4:7]),
                                     dots=len(batch)*10*(1+len(target.offers)), **metrics(trace, labels)))
            own = jg.local(*part(48, start+4))
        heads['after' if path == 'lessons' else 'single'] = (target, counts, own)
    heads['none'] = (empty, kp.EMPTY, own)
    packets = [kp.encode(own, r.offers, c) for r, c, own in heads.values()]
    if packets[-1] != wire.encode(b'JG1D', x.shape[1], (), jg.local(*part(48, 95))):
        raise ArithmeticError('residual KP state')
    output = isolated(packets, exam)
    for (state, (r, counts, own)), packet, trace in zip(heads.items(), packets, output, strict=True):
        compact = r.fuse(own)[0]
        base = kp.ke.encode(own, r.offers, (0, 0)) if r.offers else compact
        if not np.array_equal(trace[:, :4], kp.ke.apply(base, exam)[:, [0, 1, 2, 7]]):
            raise ArithmeticError('KE reference drift')
        if not np.array_equal(trace[:, 1], wire.apply(compact, exam)[:, 4]):
            raise ArithmeticError('merged pair drift')
        record[state] = dict(head=stamp(packet), bytes=len(packet), agree_bytes=len(base),
                             compact=len(compact), masks=list(kp.masks(counts)) if r.offers else [],
                             dots=10*(1+len(r.offers))*len(exam), **metrics(trace, truth))
    return record


def run(folder=None):
    if folder is None:
        name, data = 'uci', study.base.load(None)
    else:
        import panels11ji
        name, *data = study.panel(panels11ji.inputs(folder))
    start = START[name]
    return dict(name=name, schema='vw-benefit-1', published=0, size=len(data[-1]),
                panel=stamp(data[2].astype('u1').tobytes()+data[3].astype('u1').tobytes()),
                schools=[school(name, seed, *data) for seed in range(start, start+8)])


if __name__ == '__main__':
    if len(sys.argv) not in (1, 2):
        raise SystemExit('usage: benefit11kp.py [DIRECTORY]')
    print(json.dumps(run(*sys.argv[1:]), sort_keys=True, separators=(',', ':')))
