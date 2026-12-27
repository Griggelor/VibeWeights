"""Evaluate the frozen recipient before trying help on just its unresolved cases."""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import permutations, product
from pathlib import Path

import context11dk as dk
from distractors11dj import TEST_NOUNS, TEST_VERBS, TRAIN_NOUNS, forms
from events11dh import READER
from matching11df import emit
from paraphrases11df import TOPICS
from transfer11dg import fresh
from vibeweights.compact11dl import BoundedPreference
from vibeweights.fold11dj import Preference, choose
from vibeweights.neighbors11dk import Neighbors
from vibeweights.reader11dm import Decision, Reader
from vibeweights.roles11dg import RoleReader


NAMES = ('Mira', 'Oleg')
LOCAL = 'd545ade563af2faba91035a9fd07739084573bea4984d23939d099d893b7314c'
BOUNDS = '132a1204f4086455cd9552fb9e30b9e588792880b3f87aff3936079fa61a8e37'
KINDS = ('negation', 'report', 'missing', 'ambiguous')


def extra(reader):
    unit = [(f'By the {n} Jan quietly {v} the visitor called Nora', ('Jan', 'Nora'), v)
            for n, v in zip(TRAIN_NOUNS[:8], dk.inventory()[:8], strict=True)]
    return Neighbors.fit(reader, unit)


class Witness:
    """Count actual lookups independently of the routing log."""
    def __init__(self, fn):
        self.fn = fn
        self.calls = 0

    def __call__(self, left, right):
        self.calls += 1
        direction = self.fn(left, right)
        return None if direction is None else left if direction == 1 else right


def load(root):
    roles = RoleReader.load(root/'curriculum/chosen.vw', READER)
    local = Neighbors.load(root/'neighbors.vw', LOCAL)
    raw = Preference(root/'preference.vw', dk.WORD)
    robust = BoundedPreference(root/'bounded.vw', BOUNDS)
    return roles, local, dict(
        raw=Witness(lambda a, b: choose(raw.score(a), raw.score(b), False)),
        stable=Witness(robust.cancelled))


def cases():
    from holdout11dm import WORDS, positives, unsafe
    for i, (v, n) in enumerate(WORDS):
        for a, b in (NAMES, NAMES[::-1]):
            for j, text in enumerate(positives(a, v, b, n)):
                yield i, j, 'event', text, (a, v, b)
            for j, text in enumerate(unsafe(a, v, b, n)):
                yield i, j+12, KINDS[j//3], text, None


def prior():
    for _, *verbs in TOPICS:
        for v in verbs:
            for a, b in (dk.NAMES, dk.NAMES[::-1]):
                for text in fresh(a, v, b):
                    yield text, (a, v, b)
    for pairs, old in [(product(TEST_VERBS, TEST_NOUNS), True),
                       (product(TEST_VERBS, TEST_NOUNS), False), (permutations(dk.BOTH, 2), False)]:
        for v, n in pairs:
            for a, b in (dk.NAMES, dk.NAMES[::-1]):
                sentences = forms(a, v, b, n) if old else (t for _, t in dk.probes(a, v, b, n))
                for text in sentences:
                    yield text, (a, v, b)


def metrics(rows, predictions):
    correct, errors = set(), set()
    grouped = {k: Counter() for k in ('event', *KINDS)}
    paths = Counter()
    table = [[0]*4 for _ in range(24)]
    words = [[0]*4 for _ in range(16)]
    keys = ('correct', 'wrong', 'missed', 'refused')
    for idx, ((i, j, kind, _, expected), decision) in enumerate(zip(rows, predictions, strict=True)):
        value = decision.event
        if value is not None and value != expected:
            col = 1
            errors.add(idx)
        elif value is not None:
            col = 0
            correct.add(idx)
        else:
            col = 2 if expected else 3
        paths[decision.path] += 1
        grouped[kind][keys[col]] += 1
        table[j][col] += 1
        words[i][col] += 1
    data = dict(correct=len(correct), wrong=len(errors), kinds=grouped, paths=paths,
                used=sum(v.used for v in predictions), per_template=table, per_pair=words,
                digest=sha256(repr([v.event for v in predictions]).encode()).hexdigest())
    return data, correct, errors


def study(root):
    if any((root/p).exists() for p in ('relations.safetensors', 'sparse.vw')):
        raise ValueError('source still present')
    roles, local, witnesses = load(root)
    rows = tuple(cases())
    if len(rows) != 768 or len({r[3] for r in rows}) != len(rows):
        raise ArithmeticError('unexpected inventory')
    arms = {'frozen': lambda t: Decision(local.discover(roles, t, NAMES), 'frozen'),
            'none': lambda t: Decision(None, 'none'),
            'local': lambda t: Reader(roles, local).read(t, NAMES)}
    users = {'lesson': Reader(roles, local, lesson=extra(roles)),
             **{k: Reader(roles, local, choice=v) for k, v in witnesses.items()}}
    for key, model in users.items():
        arms[key] = lambda t, model=model: model.read(t, NAMES)
    stats, sets = {}, {}
    for key, fn in arms.items():
        answers = [fn(text) for _, _, _, text, _ in rows]
        result, right, wrong = metrics(rows, answers)
        if key in witnesses and witnesses[key].calls != result['used']:
            raise ArithmeticError('invocation discrepancy')
        if key == 'local':
            parent = answers
        if key in users and any(a != b and (a.path != 'uncertain' or not b.used)
                                for a, b in zip(parent, answers, strict=True)):
            raise ArithmeticError('child overrode parent or operator screen')
        stats[key] = result
        sets[key] = right, wrong
    retained = 0
    receiver = Reader(roles, local)
    for text, gold in prior():
        answer = receiver.read(text, dk.NAMES)
        if answer.event != gold or answer.path != 'local':
            raise ArithmeticError('lost a formerly correct decision')
        retained += 1
    for key in users:
        right, wrong = sets[key]
        for base in ('local', 'lesson', 'frozen'):
            old, errors = sets[base]
            stats[key]['vs_'+base] = dict(gained=len(right-old), lost=len(old-right),
                                           new_wrong=len(wrong-errors), repaired=len(errors-wrong))
        stats[key]['benefit'] = all(right > sets[b][0] and wrong <= sets[b][1]
                                     for b in (('local',) if key == 'lesson' else ('local', 'lesson')))
    return dict(arms=stats, input_digest=sha256(repr(rows).encode()).hexdigest(),
                retained=retained, columns=['correct', 'wrong', 'missed', 'refused'],
                reader=READER, context=LOCAL, raw=dk.WORD, stable=BOUNDS,
                calls={k: v.calls for k, v in witnesses.items()})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('--replay', action='store_true')
    args = parser.parse_args()
    emit(args.out/'gaps.json', study(args.out), args.replay)
