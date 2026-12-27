"""Evaluate the frozen question policies on two previous lists and a fresh list."""
import argparse
import json
from pathlib import Path

from protect11cx import PARENT
import review11cw as cw
import trial11da
from unseen11da import UNSEEN
from vibeweights.lexical11ct import LexicalHeads, encode_words


def validate():
    cw.validate()
    prior = cw.examples(0) | cw.examples(2) | cw.labels(cw.cv.FRESH) | cw.labels(cw.UNSEEN)
    fresh = cw.labels(UNSEEN)
    if len(prior) != 120 or len(fresh) != 32 or len({w for t, w in prior | fresh}) != 152:
        raise ValueError('expected 152 distinct whole words')


def overlap(model, inventory, asked):
    def cells(keys):
        return {(t, i) for t, word in keys for i in encode_words(model.ranks, word)}
    keys = set(cw.labels(inventory))
    queried = {(t, w) for t, w in keys if w in asked}
    rows = cells(queried)
    if len(queried) != 8:
        raise ValueError('unexpected question inventory')
    return dict(cells=len(rows), with_anchors=len(rows & cells(cw.examples(0))),
                with_unasked=len(rows & cells(keys - queried)))


def evaluate(path):
    validate()
    model = LexicalHeads.load(path, PARENT)
    baseline = cw.fingerprint(model)
    results = {}
    for name, words in [('CV', cw.cv.FRESH), ('CW', cw.UNSEEN), ('DA', UNSEEN)]:
        row = trial11da.run(model, words)
        row['bpe_overlap'] = overlap(model, words, row['asked'])
        results[name] = row
        if cw.digest(model.pack()) != PARENT or cw.fingerprint(model) != baseline:
            raise ArithmeticError('parent changed')
    if cw.digest(path.read_bytes()) != PARENT:
        raise ArithmeticError('parent on disk changed')
    return dict(parent=PARENT, previous_decisions=baseline, lists=results, win=results['DA']['win'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--model', required=True, type=Path)
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('--replay', action='store_true')
    args = parser.parse_args()
    report = evaluate(args.model)
    data = json.dumps(report, sort_keys=True, allow_nan=False, separators=(',', ':'))
    raw = (data + '\n').encode()
    file = args.out/'report.json'
    if args.replay:
        if file.read_bytes() != raw:
            raise ArithmeticError('restart drift')
        print('VWRESULT replay', cw.digest(raw))
    else:
        args.out.mkdir(parents=True, exist_ok=False)
        with file.open('xb') as f:
            f.write(raw)
        print('VWRESULT report', data)


if __name__ == '__main__':
    main()
