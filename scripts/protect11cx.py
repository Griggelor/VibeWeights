"""Reproduce the observed CW collision, protect previous scores, and check restart."""
from argparse import ArgumentParser
import json
from pathlib import Path

import numpy as np

import review11cw as cw
from vibeweights.lexical11ct import encode_words


PARENT = 'd6bb2d286ad4d27b39ccdf0ab8096e64e6d6f0f799e92a15f33d3450aff458a5'
UNGUARDED = '5dfe1609379dac5274ef62217e4e8bef253b2f7085234e391a60520ffedc9c02'


def _changed(base, other, key):
    topic, word = key
    j = base.names.index(topic)
    ids = encode_words(base.ranks, word)
    return {i for i in ids if base.table[i, j] != other.table[i, j]}


def experiment(base):
    cw.validate()
    current = cw.labels(cw.UNSEEN)
    anchors = cw.examples(0)
    asked = cw.questions(base, sorted(current), 2)
    answers = {k: current[k] for k in asked}
    retained = sorted((cw.examples(2).keys() | cw.labels(cw.cv.FRESH).keys()
                       | current.keys()) - answers.keys())
    if len(retained) != 80 or len(answers) != 8:
        raise ArithmeticError('changed experiment inventory')
    original = cw.predict(base, retained)
    previous = cw.revise(base, anchors, answers)
    if cw.digest(previous.pack()) != UNGUARDED:
        raise ArithmeticError('CW update not reproduced')
    changed = [k for k in retained if previous.predict(*k) != original[k]]
    if len(changed) != 1 or changed[0] not in current:
        raise ArithmeticError('CW failure not reproduced')
    bad = changed[0]
    rows = _changed(base, previous, bad)
    overlap = {w: sorted(rows & _changed(base, previous, (t, w)))
               for t, w in answers if t == bad[0] and rows & _changed(base, previous, (t, w))}
    if not overlap:
        raise ArithmeticError('no causal row overlap found')
    fixed = cw.revise(base, anchors, answers, preserve=retained)
    expected = original | anchors | answers
    if cw.predict(fixed, expected) != expected or cw.digest(base.pack()) != PARENT:
        raise ArithmeticError('new collateral effect or parent drift')
    error = max(abs(float((base.scores(w)-fixed.scores(w))[base.names.index(t)]))
                for t, w in retained)
    measured = cw.examine(cw.predict(fixed, current), cw.UNSEEN)
    if (measured['hits'], measured['reverse']['hits'], measured['reverse']['unsupported']) != (28, 630, 234):
        raise ArithmeticError('does not match exact exceptions')
    report = dict(parent=PARENT, previous=UNGUARDED, previous_flip=bad,
                  before=original[bad], after=previous.predict(*bad), restored=fixed.predict(*bad),
                  shared_rows=overlap, preserved=len(retained), anchors=len(anchors),
                  reviewed=len(answers), max_abs_retained=error, transferred=measured,
                  weights_changed=int(np.count_nonzero(base.table.view('u4') != fixed.table.view('u4'))),
                  digest=cw.digest(fixed.pack()), outputs=[cw.fingerprint(base), cw.fingerprint(fixed)])
    return fixed, report


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--model', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--replay', action='store_true')
    args = parser.parse_args()
    base = cw.LexicalHeads.load(args.model, PARENT)
    target = args.out/'protected.vw'
    log = args.out/'report.json'
    if args.replay:
        report = json.loads(log.read_bytes())
        fixed = cw.LexicalHeads.load(target, report['digest'])
        actual = [cw.fingerprint(base), cw.fingerprint(fixed)]
        if report['parent'] != PARENT or actual != report['outputs']:
            raise ArithmeticError('wrong parent or changed answers')
        print('VWRESULT protected-replay', *actual)
        return
    fixed, report = experiment(base)
    args.out.mkdir(parents=True, exist_ok=False)
    with target.open('xb') as f:
        f.write(fixed.pack())
    line = json.dumps(report, allow_nan=False, separators=(',', ':'))
    with log.open('x', encoding='utf-8') as f:
        f.write(line+'\n')
    print('VWRESULT protected', line)


if __name__ == '__main__':
    main()
