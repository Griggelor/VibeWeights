"""Teach the abstention head without importing either evaluation inventory."""
from hashlib import sha256
import json
from random import Random

import context11dk as dk
import curriculum11dg as teaching
from lessons11do import lessons
from vibeweights.assurance11do import Inquiry, Veto
from vibeweights.neighbors11dk import Neighbors
from vibeweights.reader11dm import Reader
from vibeweights.roles11dg import RoleReader
from vibeweights.tensor11cn import parse_json


LOCAL = 'd545ade563af2faba91035a9fd07739084573bea4984d23939d099d893b7314c'
SEEDS = 64
BUDGET = 8
NAMES = ('Amy', 'Ben')


def anchors():
    for text, a, _, b in teaching.lab.lessons():
        yield text, (a, b)
    pool = tuple(teaching.material())
    for i in (6, 2):
        yield pool[i].text, pool[i].names
    for text, names, _ in dk.material():
        yield text, names


def fit(root):
    roles = RoleReader.load(root/'curriculum/chosen.vw', dk.READER)
    local = Neighbors.load(root/'neighbors.vw', LOCAL)
    reader = Reader(roles, local)
    labels = dict(lessons('Amy', 'helps', 'Ben', 'chairs'))
    pool = sorted(labels, key=lambda s: sha256(s.encode()).digest())
    if len(pool) != 32:
        raise ValueError('repeated teaching item')
    units = tuple(anchors())
    model = Inquiry(reader, units, pool, NAMES)
    reverse = Inquiry(reader, units[::-1], pool[::-1], NAMES[::-1])
    history = {}
    for _ in range(BUDGET):
        q = model.ask(history)
        if q is None or q in history or q != reverse.ask(history):
            raise ArithmeticError('unstable lesson selection')
        history[q] = labels[q]
    chosen = model.fit(history)
    states = dict(chosen=chosen, full=model.fit(labels))
    for i, t in enumerate(history):
        rest = {k: v for k, v in history.items() if k != t}
        states[f'drop{i}'] = model.fit(rest)
        if model.fit({**rest, t: history[t]}) != chosen:
            raise ArithmeticError('restoration drift')
    for seed in range(SEEDS):
        states[f'random{seed}'] = model.fit({t: labels[t] for t in Random(seed).sample(pool, BUDGET)})
    folder = root/'veto'
    folder.mkdir()
    pins = {}
    for key, head in states.items():
        raw = head.pack()
        pins[key] = sha256(raw).hexdigest()
        with (folder/(key+'.vw')).open('xb') as f:
            f.write(raw)
    record = dict(queries=list(history.items()), protected=len(units), pins=pins)
    data = json.dumps(record, sort_keys=True, separators=(',', ':')).encode()
    with (folder/'index.json').open('xb') as f:
        f.write(data)
    print('VWINFO index', sha256(data).hexdigest(), record['queries'], sorted(chosen.patterns))


def load(root, pin):
    folder = root/'veto'
    raw = (folder/'index.json').read_bytes()
    if sha256(raw).hexdigest() != pin:
        raise ValueError('unexpected lesson index')
    data = parse_json(raw)
    return data, {k: Veto.load(folder/(k+'.vw'), v) for k, v in data['pins'].items()}
