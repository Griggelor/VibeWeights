"""Separate learned inference from verb pairing and recheck a detached 256-D head."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np

from fields11dc import challenge, rows
from paraphrases11dc import TOPICS
from vibeweights import binding11dc as b
from vibeweights.tensor11cn import parse_json


def inventory():
    words = sorted(w for _, *verbs in TOPICS for w in verbs)
    prior = {r[1] for _, rules, _, _, _ in rows() for r in rules}
    if (len(set(words)) != 96 or len(words) != 96 or len({t[0] for t in TOPICS}) != 24
            or set(words) & prior or not all(w.isascii() and w.islower() and w.isalpha() for w in words)):
        raise ValueError('bad held-out paraphrases')
    return words


def character(words):
    def grams(w):
        s = '^'+w+'$'
        return Counter(s[i:i+k] for k in (2, 3, 4) for i in range(len(s)-k+1))
    data = [grams(w) for w in words]
    names = sorted(set().union(*data))
    return {w: b.unit(np.array([row[k] for k in names], float))
            for w, row in zip(words, data, strict=True)}


def cosine(table):
    return lambda x, y: float(table[x] @ table[y])


def fit():
    teaching = [(r, f, q, y) for split, r, f, q, y in rows() if split == 'train']
    counts = b.fit(teaching)
    hits = 0
    for split, rules, facts, query, gold in rows():
        if split == 'train':
            continue
        crossed = b.align([a[1] for a in rules], [a[1] for a in facts], lambda x, y: int(x == y))
        hits += b.answer(counts, rules, facts, query, crossed) == gold
    if len(teaching) != 128 or hits != 192:
        raise ArithmeticError('failed structured CZ control')
    return counts


def evaluate(counts, score=None, *, forced=None, compact=None, topics=TOPICS):
    decisions, correct, wrong, tied = [], [], [], []
    hits = unsupported = 0
    for topic in topics:
        expected = None
        for rules, facts, query, gold, swapped in challenge(topic):
            if forced is None:
                crossed = b.align([r[1] for r in rules], [r[1] for r in facts], score)
            else:
                crossed = swapped ^ forced
            outcome = 0 if crossed is None else (1 if crossed == swapped else -1)
            if expected is not None and outcome != expected:
                raise ArithmeticError('order-dependent assignment')
            expected = outcome
            pred = b.answer(counts, rules, facts, query, crossed)
            if compact is not None and compact.predict(rules, facts, query) != pred:
                raise ArithmeticError('detached prediction differs')
            code = 4 if pred is None else pred
            if swapped and decisions[-1] != code:
                raise ArithmeticError('order-dependent conclusion')
            decisions.append(code)
            hits += int(code == gold)
            unsupported += int(code != gold and code < 2)
        {0: tied, 1: correct, -1: wrong}[expected].append(topic[0])
    if len(decisions) != 64*len(topics):
        raise ArithmeticError('wrong comparison size')
    return dict(pairs=len(correct), mismatched=wrong, ties=tied, correct=hits,
                unsupported=unsupported, abstain=decisions.count(4),
                predictions=sha256(bytes(decisions)).hexdigest())


def check(compact):
    return evaluate(compact.counts, cosine({v: compact.vector(v) for v in inventory()}), compact=compact)


def build(root, dest):
    from sharing11db import FRONT, MLP, Trunk
    trunk = Trunk(root, FRONT, MLP)
    front = trunk.front
    counts = fit()
    raw = b.compress(front, counts)
    pin = sha256(raw).hexdigest()
    dest.mkdir(parents=True, exist_ok=False)
    file = dest/'binding.vw'
    with file.open('xb') as f:
        f.write(raw)
    model = b.Binding.load(file, pin)
    if not np.array_equal(model.counts, counts):
        raise ArithmeticError('weights changed')
    words = inventory()
    full = {w: b.unit(front.embeddings(front.tokenize(w)).mean(axis=0, dtype=float)) for w in words}
    states = {w: b.unit(trunk.encode(w).astype(float)) for w in words}
    rotated = {k: full[v] for k, v in zip(words, words[1:]+words[:1], strict=True)}
    arms = dict(oracle=evaluate(counts, forced=False), inverted=evaluate(counts, forced=True),
                identity=evaluate(counts, lambda x, y: int(x == y)),
                character=evaluate(counts, cosine(character(words))),
                rotated=evaluate(counts, cosine(rotated)), full=evaluate(counts, cosine(full)),
                context=evaluate(counts, cosine(states)), compact=check(model))
    if (arms['oracle']['correct'] != 1536 or arms['inverted']['correct'] != 768
            or arms['identity']['abstain'] != 1536):
        raise ArithmeticError('invalid binding controls')

    def wins(row):
        return (all(row['pairs'] > arms[k]['pairs'] and row['correct'] > arms[k]['correct']
                    for k in ('character', 'rotated', 'identity'))
                and row['unsupported'] <= arms['character']['unsupported'])

    a, z = arms['full'], arms['compact']
    report = dict(arms=arms, front=FRONT, mlp=MLP, tokens=len(model.ranks), sha256=pin, bytes=len(raw),
                  structured_cz=192, train=int(counts.sum()), occupied=int(counts.any(axis=1).sum()),
                  context_calls=trunk.calls, positions=trunk.positions,
                  accepted=wins(a), compact_quality=(wins(z) and z['pairs'] >= a['pairs']-1
                                                    and z['unsupported'] <= a['unsupported']))
    data = json.dumps(report, allow_nan=False, sort_keys=True, separators=(',', ':'))
    with (dest/'report.json').open('xb') as f:
        f.write((data+'\n').encode())
    print('VWRESULT report', data)


def replay(dest):
    raw = (dest/'report.json').read_bytes()
    report = parse_json(raw)
    model = b.Binding.load(dest/'binding.vw', report['sha256'])
    if check(model) != report['arms']['compact']:
        raise ArithmeticError('restart drift')
    if any(m in sys.modules for m in ('torch', 'mlx', 'transformers', 'mlx_vlm',
                                      'vibeweights.front11cy', 'sharing11db')):
        raise ArithmeticError('unexpected runtime')
    print('VWRESULT replay', sha256(raw).hexdigest())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True, type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--front', type=Path)
    mode.add_argument('--replay', action='store_true')
    args = parser.parse_args()
    if args.replay:
        replay(args.out)
    else:
        build(args.front, args.out)
