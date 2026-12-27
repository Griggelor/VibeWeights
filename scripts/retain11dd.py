"""Preserve lowercase semantic geometry under the original 32 MiB cap."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np

import assign11dc as dc
from paraphrases11dd import TOPICS
from vibeweights.geometry11dd import Geometry, compress, encode_words, unit
from vibeweights.tensor11cn import parse_json


def groups():
    old = dc.inventory()
    previous = set(old) | {r[1] for _, rules, _, _, _ in dc.rows() for r in rules}
    words = sorted(w for _, *verbs in TOPICS for w in verbs)
    if (len(set(words)) != 64 or len(words) != 64 or set(words) & previous
            or len(set(t[0] for t in TOPICS+dc.TOPICS)) != 40
            or not all(w.isascii() and w.islower() and w.isalpha() for w in words)):
        raise ValueError('invalid fresh test inventory')
    return {'DC': (dc.TOPICS, old), 'DD': (TOPICS, words)}


def detached(model, topics, words):
    table = {w: model.vector(w) for w in words}
    return dc.evaluate(model.counts, dc.cosine(table), compact=model, topics=topics)


def compare(front, model, prior, topics, words):
    counts = model.counts
    reverse = {i: k for k, i in front.ranks.items()}
    keys = list(model.ranks)
    full = {}
    for word in words:
        ids = front.tokenize(word)
        if [reverse[i] for i in ids] != [keys[i] for i in encode_words(model.ranks, word)]:
            raise ArithmeticError('token sequence drift')
        full[word] = unit(front.embeddings(ids).mean(axis=0, dtype=float))
    rotated = {k: full[v] for k, v in zip(words, words[1:]+words[:1], strict=True)}

    def evaluate(score):
        return dc.evaluate(counts, score, topics=topics)

    arms = dict(full=evaluate(dc.cosine(full)), rotated=evaluate(dc.cosine(rotated)),
                identity=evaluate(lambda a, b: int(a == b)), character=evaluate(dc.cosine(dc.character(words))),
                projected=detached(prior, topics, words), retained=detached(model, topics, words))
    base, new = arms['full'], arms['retained']

    def wins(row):
        return (all(row['pairs'] > arms[k]['pairs'] and row['correct'] > arms[k]['correct']
                    for k in ('identity', 'rotated', 'character'))
                and row['unsupported'] <= arms['character']['unsupported'])

    changed = (set(base['mismatched']) ^ set(new['mismatched'])) | (set(base['ties']) ^ set(new['ties']))
    return dict(arms=arms, same=base == new, full_win=wins(base), retained_win=wins(new),
                changed=sorted(changed), worst_cosine_drift=max(
                    float(abs(full[a] @ full[b] - model.vector(a) @ model.vector(b)))
                    for _, v, p, w, q in topics for a in (v, w) for b in (p, q)))


def build(root, dest):
    from sharing11db import FRONT, MLP
    from vibeweights.front11cy import Front
    from tempfile import TemporaryDirectory
    front = Front(root, dict(depth=1, front=FRONT, mlps=[dict(pin=MLP)]))
    counts = dc.fit()
    data = compress(front, counts)
    digest = sha256(data).hexdigest()
    dest.mkdir(parents=True, exist_ok=False)
    file = dest/'geometry.vw'
    with file.open('xb') as f:
        f.write(data)
    model = Geometry.load(file, digest)
    if not np.array_equal(model.counts, counts):
        raise ArithmeticError('class weights changed')
    with TemporaryDirectory() as work:
        proj = Path(work)/'projection.vw'
        prev = dc.b.compress(front, counts)
        if sha256(prev).hexdigest() != '68e247d3f85f3cbee2d7cafc8a8799eb31ca91e9bf968c7d9e7c0f09db825c54':
            raise ArithmeticError('prior model changed')
        proj.write_bytes(prev)
        old = dc.b.Binding.load(proj, sha256(prev).hexdigest())
    studies = {k: compare(front, model, old, *args) for k, args in groups().items()}
    reference = studies['DC']['arms']
    if (reference['full']['predictions'] != '584488ec8ca46294cbb6362661dc782cc3b9caffca1a8a8e784b8d4ddec4a13d'
            or reference['projected']['predictions'] != 'be1d4e59fc12966477e68e3f5a82f075966f576596f37dc8c6eb940d3fd50ed8'):
        raise ArithmeticError('prior decisions changed')
    report = dict(front=FRONT, mlp=MLP, sha256=digest, bytes=len(data), bits=model.bits,
                  tokens=len(model.ranks), studies=studies, fresh_pass=studies['DD']['full_win'],
                  unchanged=all(s['same'] for s in studies.values()))
    body = json.dumps(report, sort_keys=True, allow_nan=False, separators=(',', ':'))
    with (dest/'report.json').open('xb') as f:
        f.write((body+'\n').encode())
    print('VWRESULT report', body)


def replay(dest):
    raw = (dest/'report.json').read_bytes()
    report = parse_json(raw)
    model = Geometry.load(dest/'geometry.vw', report['sha256'])
    for k, args in groups().items():
        if detached(model, *args) != report['studies'][k]['arms']['retained']:
            raise ArithmeticError('restart drift '+k)
    if any(m in sys.modules for m in ('torch', 'mlx', 'transformers', 'mlx_vlm',
                                      'vibeweights.front11cy', 'sharing11db')):
        raise ArithmeticError('unexpected runtime')
    print('VWRESULT replay', sha256(raw).hexdigest())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True, type=Path)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument('--front', type=Path)
    modes.add_argument('--replay', action='store_true')
    args = parser.parse_args()
    if args.replay:
        replay(args.out)
    else:
        build(args.front, args.out)
