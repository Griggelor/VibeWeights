"""Train only on DC verbs and plural nouns, then remove DE before using the head."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from assign11dc import character, inventory
from distractors11dj import TRAIN_NOUNS, TEST_NOUNS, TEST_VERBS, forms
from events11dh import READER
from matching11df import DE_PIN, emit
from roles11dg import NAMES
from transfer11dg import fresh
from paraphrases11df import TOPICS
from vibeweights import fold11dj as dj, native11cr as cr
from vibeweights.exact11de import Exact
from vibeweights.roles11dg import RoleReader
from vibeweights.tensor11cn import parse_json


def tally(values):
    raw = bytes(0 if v is None else 1 if v == 1 else 2 for v in values)
    return dict(correct=raw.count(1), wrong=raw.count(2), abstain=raw.count(0),
                digest=sha256(raw).hexdigest())


def gaps(scores):
    """Verb minus distractor, in fixed verb-major order."""
    return (scores[:32, None]-scores[None, 32:]).reshape(-1, *scores.shape[1:])


def signs(values):
    return [1 if v > dj.EPS else -1 if v < -dj.EPS else None for v in values]


def choice(head, stable):
    return [dj.choose(head.score(a), head.score(b), stable)
            for a in TEST_VERBS for b in TEST_NOUNS]


def fold_rows(source, count, weights):
    output = np.empty((count, 3))
    for start in range(0, count, 512):
        end = min(start+512, count)
        chunk = {cr.EMBED+'.'+part: source.rows(cr.EMBED+'.'+part, start, end)
                 for part in ('weight', 'scales', 'biases')}
        output[start:end] = dj.project(cr.affine8(chunk, cr.EMBED, 64), weights)
    return output


def fit(root):
    train = inventory()+list(TRAIN_NOUNS)
    y = np.r_[np.ones(96), -np.ones(32)]
    path = root/'preference.vw'
    with Exact(root/'relations.safetensors', DE_PIN) as donor:
        tokens = [k.decode() for k in donor.ranks]
        if len(tokens) != 25301 or list(donor.ranks.values()) != list(range(len(tokens))):
            raise ArithmeticError('unexpected tokenizer')

        def ids(w):
            return cr.encode_words(donor.ranks, w)

        def matrix(words, offset=0):
            def row(i):
                return cr.affine8(donor.source, cr.EMBED, 64, (i+offset) % len(tokens))
            return np.stack([np.mean([row(i) for i in ids(w)], axis=0, dtype=float) for w in words])

        taught = matrix(train)
        weights = dj.fit(taught, y)
        # Freeze the entire package before reading the held-out lists.
        projection = fold_rows(donor.source, len(tokens), weights)
        blob = dj.pack(tokens, projection)
        with path.open('xb') as f:
            f.write(blob)
        pin = sha256(blob).hexdigest()
        head = dj.Preference(path, pin)
        test = list(TEST_VERBS+TEST_NOUNS)
        if len(set(train+test)) != 192:
            raise ValueError('word overlap')
        held = matrix(test)
        base = gaps(held @ weights.sum(axis=1))
        ref = signs(base)
        stable = choice(head, True)
        score_drift = np.max(np.abs(gaps(np.array([head.score(w)[0] for w in test]))-base))
        if (score_drift > 1e-9 or ref != choice(head, False)
                or any(a is not None and a != b for a, b in zip(stable, ref, strict=True))):
            raise ArithmeticError('detached prediction changed')
        # Refit the 128 perturbed objectives together, with centered FP64 test inputs.
        center = taught.mean(axis=0)
        scale = np.linalg.norm(taught-center)/np.sqrt(len(y))
        z = (taught-center)/scale
        flips = np.tile(y[:, None], (1, len(y)))-2*np.diag(y)
        solution = np.linalg.solve(z @ z.T+.1*np.eye(len(y)), flips)
        perturbed = gaps(((held-center)/scale @ z.T) @ solution)
        changed = np.abs(perturbed) <= dj.EPS
        changed |= np.sign(perturbed) != np.sign(base[:, None])
        fragile = changed.any(axis=1)
        if any(a is not None and f for a, f in zip(stable, fragile, strict=True)):
            raise ArithmeticError('label flip changed protected decision')

        def compare(features):
            linear = dj.fit(features[:128], y).sum(axis=1)
            return tally(signs(gaps(features[128:] @ linear)))

        chars = character(train+test)
        controls = dict(spelling=compare(np.stack([chars[w] for w in train+test])),
                        lengths=compare(np.array([[len(w), len(ids(w))] for w in train+test])),
                        shifted=compare(matrix(train+test, offset=-1)))
        proof = dict(bytes=len(blob), pin=pin, de=DE_PIN, controls=controls, tokens=len(tokens),
                     score_drift=float(score_drift), reference=tally(ref), stable=tally(stable),
                     fragile=int(fragile.sum()), max_changed=int(changed.sum(axis=0).max()),
                     single_flips=int(changed.size), stable_violations=0)
        with (root/'comparison.json').open('x') as out:
            json.dump(proof, out, sort_keys=True, allow_nan=False)


def position(reader, text, method):
    words = text.split()
    candidates = [w for w in words if w.islower() and w.endswith('s') and w not in reader.background]
    if len(candidates) != 2:
        raise ArithmeticError('requires two candidates')
    if method == 'distance':
        costs = [sum(abs(words.index(w)-words.index(n)) for n in NAMES) for w in candidates]
        if costs[0] == costs[1]:
            return None
        index = int(costs[1] < costs[0])
    else:
        index = int(method == 'last')
    return reader.read(text, NAMES, candidates[index])


def study(root):
    if (root/'relations.safetensors').exists():
        raise ValueError('move or discard the DE source before replay')
    data = parse_json((root/'comparison.json').read_bytes())
    reader = RoleReader.load(root/'curriculum/chosen.vw', READER)
    head = dj.Preference(root/'preference.vw', data['pin'])
    if (data['de'] != DE_PIN or tally(choice(head, False)) != data['reference']
            or tally(choice(head, True)) != data['stable']):
        raise ArithmeticError('detached replay mismatch')
    tests = {k: [] for k in ('parent', 'first', 'last', 'distance', 'raw', 'stable')}
    for v in TEST_VERBS:
        for noun in TEST_NOUNS:
            for a, b in (NAMES, NAMES[::-1]):
                for text in forms(a, v, b, noun):
                    for key in tests:
                        if key == 'parent':
                            pred = reader.discover(text, NAMES)
                        elif key in ('raw', 'stable'):
                            pred = head.discover(reader, text, NAMES, stable=key == 'stable')
                        else:
                            pred = position(reader, text, key)
                        tests[key].append(None if pred is None else 1 if pred == (a, v, b) else -1)
    data['readings'] = {k: tally(v) for k, v in tests.items()}
    for key, source in [('raw', 'reference'), ('stable', 'stable')]:
        if any(data['readings'][key][k] != 8*data[source][k] for k in ('correct', 'wrong', 'abstain')):
            raise ArithmeticError('unexpected change after role extraction')
    old = 0
    for _, *verbs in TOPICS:
        for v in verbs:
            for a, b in (NAMES, NAMES[::-1]):
                for text in fresh(a, v, b):
                    if (reader.discover(text, NAMES) != (a, v, b)
                            or head.discover(reader, text, NAMES) != (a, v, b)):
                        raise ArithmeticError('earlier lesson lost')
                    old += 1
    data['retained'] = old
    data['reader'] = READER
    data['word_gain'] = data['reference']['correct'] > max(
        512, *(v['correct'] for v in data['controls'].values()))
    data['coverage'] = data['stable']['abstain'] <= 512
    data['beats_position'] = data['readings']['raw']['correct'] > data['readings']['distance']['correct']
    return data


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('stage', choices=('fit', 'run', 'replay'))
    args = parser.parse_args()
    if args.stage == 'fit':
        fit(args.out)
    else:
        emit(args.out/'preference.json', study(args.out), args.stage == 'replay')
