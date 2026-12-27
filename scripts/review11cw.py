"""Ask about uncertain words, compare equal-cost review and edit detached weights."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

import holdout11cv as cv
import meaning11cs as cs
from unseen11cw import UNSEEN
from vibeweights.implication11ch import infer
from vibeweights.lexical11ct import LexicalHeads
from vibeweights.questions11cw import questions
from vibeweights.revise11cw import revise


def labels(inventory):
    return {(t, w): sign for t, pair in inventory.items()
            for sign, words in zip((-1, 1), pair, strict=True) for w in words}


def examples(split):
    return labels({t: [g.split() for g in groups[split:split+2]]
                   for t, groups in cs.WORDS.items()})


def validate():
    seen = set()
    for data, n in [(examples(0), 32), (examples(2), 24), (labels(cv.FRESH), 32),
                    (labels(UNSEEN), 32)]:
        words = {w for t, w in data}
        if (len(data) != n or len(words) != n or seen & words
                or any(not w.isascii() or not w.isalpha() or not w.islower() for w in words)
                or any(sum(t == topic and sign == v for (t, _), v in data.items()) != n//8
                       for topic in cs.WORDS for sign in (-1, 1))):
            raise ValueError('invalid or overlapping word sets')
        seen |= words


def random_expectation(gold, votes):
    """Exact marginalization of two distinct topics. No independence across cases assumed."""
    grouped = {t: {w: v for (topic, w), v in gold.items() if topic == t} for t in cs.WORDS}
    counts = cv._counts()
    head = cv.archive()
    for first, second, goal, reverse, sign, truth in cv._exam(grouped):
        if not reverse:
            continue
        if first[0] == second[0]:
            raise ArithmeticError('dependent queries')
        for a, aw in [(votes[first], 3), (gold[first], 1)]:
            for b, bw in [(votes[second], 3), (gold[second], 1)]:
                pred = None
                if a and b:
                    pred = infer(head, cv._edges(b, goal, True), (a*sign,), 3).value
                tmp = cv._counts()
                cv._score(tmp, truth, pred)
                for key in counts:
                    counts[key] += tmp[key]*aw*bw/16
    return dict(found=sum(votes[k] != v for k, v in gold.items())/4, reverse=counts)


def examine(votes, inventory):
    result = cv.run(lambda t, w: votes[t, w], inventory=inventory)
    paths = result['paths']
    if (paths['ideal']['ch']['reverse']['hits'] != 768
            or paths['off']['missing_signal'] != 6144 or result['conflicts_blocked'] != 16
            or paths['model']['ch']['forward']['hits'] != 0
            or paths['model']['ch']['reverse'] != paths['model']['direct']['reverse']):
        raise ArithmeticError('logic controls changed')
    return dict(hits=result['words']['hits'], ties=result['words']['ties'],
                reverse=paths['model']['ch']['reverse'])


def predict(model, data):
    return {k: model.predict(*k) for k in data}


def digest(raw):
    return sha256(raw).hexdigest()


def trial(model, inventory, out):
    gold = labels(inventory)
    keys = sorted(gold)
    chosen = questions(model, keys, per_topic=2)
    if len(set(chosen)) != 8:
        raise ArithmeticError('wrong review budget')
    before = predict(model, keys)
    # This is the only feedback delivered to the update. Each list starts from scratch.
    answers = {k: gold[k] for k in chosen}
    found = sum(answers[k] != before[k] for k in answers)
    table = before | answers
    fixed = revise(model, examples(0), answers)
    blob = fixed.pack()
    with out.open('xb') as f:
        f.write(blob)
    held = LexicalHeads.load(out, digest(blob))
    if held.pack() != blob or not np.array_equal(fixed.table, held.table):
        raise ArithmeticError('reload changed')
    revised = predict(held, keys)
    anchors, known = examples(0), examples(2)
    if predict(held, anchors) != anchors or predict(held, answers) != answers:
        raise ArithmeticError('lost anchor or reviewed answer')
    base = examine(before, inventory)
    abstain = examine(before | dict.fromkeys(chosen, 0), inventory)
    oracle = examine(table, inventory)
    edit = examine(revised, inventory)
    random = random_expectation(gold, before)
    win = (found > random['found']
           and oracle['reverse']['hits'] >= random['reverse']['hits']
           and oracle['reverse']['unsupported'] < random['reverse']['unsupported'])
    old = predict(model, known)
    new = predict(held, known)
    report = dict(asked=[list(k) for k in chosen], found=found, beats_random=win,
                  original=base, abstain=abstain, exact=oracle, revised=edit,
                  random=random, sha256=digest(blob), weights_changed=int(np.count_nonzero(
                      model.table.view('u4') != held.table.view('u4'))),
                  old_hits=sum(old[k] == v for k, v in known.items()),
                  new_hits=sum(new[k] == v for k, v in known.items()),
                  old_flips=sum(v != new[k] for k, v in old.items()),
                  unasked_flips=sum(revised[k] != table[k] for k in keys if k not in answers))
    return held, report


def fingerprint(model):
    votes = predict(model, examples(0) | examples(2) | labels(cv.FRESH) | labels(UNSEEN))
    return digest(np.array([votes[k] for k in sorted(votes)], dtype='i1').tobytes())


def build(model, out):
    validate()
    original = model.pack()
    out.mkdir(parents=True, exist_ok=False)
    previous, first = trial(model, cv.FRESH, out/'previous.vw')
    transfer = examine(predict(previous, labels(UNSEEN)), UNSEEN)
    current, second = trial(model, UNSEEN, out/'new.vw')
    if model.pack() != original:
        raise ArithmeticError('parent modified')
    return dict(family='ct', parent=digest(original), previous=first, transfer=transfer,
                new=second, outputs=[fingerprint(m) for m in (model, previous, current)])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--model', required=True, type=Path)
    parser.add_argument('--digest', required=True)
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('--replay', action='store_true')
    args = parser.parse_args()
    model = LexicalHeads.load(args.model, args.digest)
    log = args.out/'report.json'
    if args.replay:
        report = json.loads(log.read_bytes())
        outputs = [fingerprint(model)]
        for kind in ('previous', 'new'):
            updated = LexicalHeads.load(args.out/(kind+'.vw'), report[kind]['sha256'])
            outputs.append(fingerprint(updated))
        if args.digest != report['parent'] or outputs != report['outputs']:
            raise ArithmeticError('wrong origin or changed predictions')
        print('VWRESULT review-replay', *outputs)
    else:
        data = build(model, args.out)
        line = json.dumps(data, allow_nan=False, separators=(',', ':'))
        with log.open('x', encoding='utf-8') as f:
            f.write(line+'\n')
        print('VWRESULT review', line)


if __name__ == '__main__':
    main()
