"""Weights-only inference worker. No model file, answer table, examples or grader."""
import json
import sys
import numpy as np
from vibeweights.pupil11ar import Learner

ITEMS = ('Kiesel', 'Muschel', 'Feder', 'Blatt')
WORDS = ('rot', 'blau')


def parse(text):
    if text.startswith('Start '):
        item, path = text[6:].split(' über ')
        steps = path.split(' und dann ')
    else:
        path, item = text.split(' ab ')
        steps = path.split(' gefolgt von ')
    return [WORDS.index(w) for w in steps], ITEMS.index(item)


def answer(state, questions):
    if set(state) != {'direction', 'weights'}:
        raise ValueError('only weights are permitted')
    net = Learner().load({'weights': state['weights']})
    order = np.asarray(state['direction'], dtype=float)
    if order.shape != (2,) or not np.isfinite(order).all():
        raise ValueError('invalid order scores')
    outputs = []
    for line in questions:
        ops, x = parse(line)
        if order[0] == order[1]:
            p = (net.distribution(ops, x) + net.distribution(ops[::-1], x)) / 2
        else:
            p = net.distribution(ops if order[0] > order[1] else ops[::-1], x)
        outputs.append(ITEMS[int(p.argmax())] if p.max() >= .9 else None)
    return outputs


if __name__ == '__main__':
    questions, states = json.load(sys.stdin)
    json.dump([answer(s, questions) for s in states], sys.stdout)
