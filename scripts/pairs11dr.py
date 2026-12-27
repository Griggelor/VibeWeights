"""Fit and reload three skills from order-neutral contrast offers."""
from hashlib import sha256
import json
from random import Random

from contrasts11dr import lessons
import teach11do as teach
from vibeweights.assurance11do import Inquiry
from vibeweights.contrast11dr import Contrasts, Heads, Neighbors, Veto


def earlier(reader):
    labels = dict(teach.lessons('Amy', 'helps', 'Ben', 'chairs'))
    model = Inquiry(reader, teach.anchors(), tuple(labels), teach.NAMES)
    history = {}
    for _ in range(teach.BUDGET):
        q = model.ask(history)
        history[q] = labels[q]
    return history, model.fit(history)


def course(reader):
    inventory = {tuple(sorted(pair)): (pair[0], 'helps')
                 for pair in lessons('Amy', 'helps', 'Ben', 'chairs')}
    if len(inventory) != 24:
        raise ArithmeticError('unexpected inventory')
    history, previous = earlier(reader)
    anchors = [*teach.anchors(), *((t, teach.NAMES) for t, ok in history.items() if ok)]
    model = Contrasts(reader, teach.NAMES, tuple(inventory), anchors,
                      prior=previous)
    labels = {}
    for _ in range(teach.BUDGET):
        q = model.ask(labels)
        if q is None or q in labels:
            raise ArithmeticError('question drift')
        labels[q] = inventory[q]
    states = dict(chosen=model.fit(labels), full=model.fit(inventory))
    for seed in range(teach.SEEDS):
        sample = Random(seed).sample(model.pool, teach.BUDGET)
        states[f'random{seed}'] = model.fit({p: inventory[p] for p in sample})
    for i, p in enumerate(labels):
        reduced = {q: v for q, v in labels.items() if p != q}
        states[f'drop{i}'] = model.fit(reduced)
        restored = model.fit({**reduced, p: labels[p]})
        if blobs(restored) != blobs(states['chosen']):
            raise ArithmeticError('lost lesson after restoration')
    return [model.pool.index(q) for q in labels], states


def blobs(head):
    return head.rejection.pack(), head.solo.pack(), head.lesson.pack()


def fit(root):
    roles = teach.RoleReader.load(root/'curriculum/chosen.vw', teach.dk.READER)
    local = teach.Neighbors.load(root/'neighbors.vw', teach.LOCAL)
    queries, states = course(teach.Reader(roles, local))
    folder = root/'contrasts'
    folder.mkdir()
    manifest = {}
    for key, heads in states.items():
        manifest[key] = []
        for i, raw in enumerate(blobs(heads)):
            with (folder/f'{key}.{i}.vw').open('xb') as f:
                f.write(raw)
            manifest[key].append(sha256(raw).hexdigest())
    meta = dict(queries=queries, files=manifest)
    raw = json.dumps(meta, sort_keys=True, separators=(',', ':')).encode()
    with (folder/'index.json').open('xb') as f:
        f.write(raw)
    print('VWINFO index', sha256(raw).hexdigest(), queries)


def load(root, pin):
    folder = root/'contrasts'
    raw = (folder/'index.json').read_bytes()
    if sha256(raw).hexdigest() != pin:
        raise ValueError('unexpected contrast index')
    data = teach.parse_json(raw)
    heads = {k: Heads(*(cls.load(folder/f'{k}.{i}.vw', digest)
                         for i, (cls, digest) in enumerate(zip((Veto, Veto, Neighbors), pins, strict=True))))
             for k, pins in data['files'].items()}
    return data, heads
