"""Cross the same words with conflicting positional cues and reversible readings."""
from hashlib import sha256
from itertools import permutations, product
from pathlib import Path
import argparse

from distractors11dj import TRAIN_NOUNS, TEST_NOUNS, TEST_VERBS, forms
from lexical11dj import NAMES, READER, inventory, position, tally
from matching11df import emit
from vibeweights.fold11dj import Preference
from vibeweights.neighbors11dk import Neighbors
from vibeweights.roles11dg import RoleReader


WORD = '07607343ea73c5f77ef1cfbd50e143e8b3a74d8782d4ba4e2f0f1ecd1fb395d6'
BOTH = ('guards', 'nurses', 'judges', 'coaches', 'guides', 'tutors',
        'hosts', 'escorts', 'monitors', 'mentors', 'sponsors', 'recruits')


def material():
    for v, n in zip(inventory(), TRAIN_NOUNS*3, strict=True):
        for a, b in (('Jan', 'Nora'), ('Nora', 'Jan')):
            for text in forms(a, v, b, n):
                yield text, ('Jan', 'Nora'), v


def probes(a, v, b, n):
    return (
        ('near', f'The one who {v} {b} near the {n} is {a}'),
        ('near', f'It is {b} beside the {n} whom {a} {v}'),
        ('tie', f'The person named {a} near the {n} {v} {b}'),
        ('tie', f'{a} {v} the person by the {n} named {b}'),
        ('far', f'A little way from the {n} {a} {v} {b}'),
        ('far', f'It is {a} who {v} {b} among the {n}'),
    )


def study(local, word, reader, pairs, previous=False):
    votes, calls = {}, {'local_first': 0, 'word_first': 0}
    count = 0
    for v, n in pairs:
        for a, b in (NAMES, NAMES[::-1]):
            items = [('old', t) for t in forms(a, v, b, n)] if previous else probes(a, v, b, n)
            for group, text in items:
                context = local.discover(reader, text, NAMES)
                stable = word.discover(reader, text, NAMES)
                raw = word.discover(reader, text, NAMES, stable=False)
                distance = position(reader, text, 'distance')
                # All arms are measured separately, so a call count describes
                # logical fallback choices, not wall-clock savings.
                calls['local_first'] += context is None
                calls['word_first'] += stable is None
                arms = dict(local=context, word=raw, stable=stable, distance=distance,
                            local_first=context or stable, word_first=stable or context)
                for key, result in arms.items():
                    value = None if result is None else 1 if result == (a, v, b) else -1
                    for segment in (group, 'all'):
                        votes.setdefault(segment, {}).setdefault(key, []).append(value)
                count += 1
    return dict(n=count, second=calls,
                groups={seg: {k: tally(v) for k, v in rows.items()} for seg, rows in votes.items()})


def run(root, stage):
    file = root/'neighbors.vw'
    reader = RoleReader.load(root/'curriculum/chosen.vw', READER)
    if stage == 'fit':
        with file.open('xb') as f:
            f.write(Neighbors.fit(reader, material()).pack())
        return
    if (root/'relations.safetensors').exists():
        raise ValueError('unexpected source package')
    pin = 'd545ade563af2faba91035a9fd07739084573bea4984d23939d099d893b7314c'
    local = Neighbors.load(file, pin)
    word = Preference(root/'preference.vw', WORD)
    old = study(local, word, reader, product(TEST_VERBS, TEST_NOUNS), True)
    new = study(local, word, reader, product(TEST_VERBS, TEST_NOUNS))
    dual = study(local, word, reader, permutations(BOTH, 2))
    if (old['groups']['all']['word']['digest'] != '7adcb52451e5cf7fe46dd42e9fefc8d0f4c05c3ef511c1fad2905ee76d567b20'
            or old['groups']['all']['stable']['digest'] != 'a900efe992b8b65b42a6942834d916270b9dd8939713cdaab9f45429a5fb27ef'
            or dual['groups']['all']['word']['correct']*2 > dual['n']):
        raise ArithmeticError('changed DJ predictions or lexical asymmetry')
    for data in (new, dual):
        for group, target in [('near', 'wrong'), ('tie', 'abstain'), ('far', 'correct')]:
            if data['groups'][group]['distance'][target]*3 != data['n']:
                raise ArithmeticError('unexpected positional cue')

    def improves(data, gain):
        rows = data['groups']['all']
        return (rows['local_first']['correct'] >= rows['local']['correct']+gain
                and rows['local_first']['wrong'] <= rows['local']['wrong'])

    report = dict(pin=pin, bytes=file.stat().st_size, receiver=READER, word=WORD, old=old,
                  shifted=new, reversible=dual,
                  accepted=improves(new, 1) and improves(dual, 0) and improves(old, 0))
    emit(root/'context.json', report, stage == 'replay')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('stage', choices=('fit', 'run', 'replay'))
    args = parser.parse_args()
    run(args.out, args.stage)
