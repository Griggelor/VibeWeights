"""Role transfer through observations in six independently written forms."""
import argparse
from hashlib import sha256
from pathlib import Path

from matching11df import DE_PIN, emit, summary
from paraphrases11df import TOPICS
from relations11cz import TRAIN
from scenes11df import scenes
from utterances11dg import teach, holdout
from vibeweights.exact11de import Exact
from vibeweights.open11df import Case, Similarity, infer
from vibeweights.roles11dg import RoleReader


NAMES = ('Leo', 'Pia')


def lessons():
    for a, b, first, second, _ in TRAIN:
        for verb in (first, second):
            for subject, obj in ((a, b), (b, a)):
                for text in teach(subject, verb, obj):
                    yield text, subject, verb, obj


def read(model, method, text, verb, names=NAMES):
    if method == 'discover':
        return model.discover(text, names)
    if method == 'learned':
        return model.read(text, names, verb)
    tokens = text.split()
    people = [w for w in tokens if w in names]
    if method == 'first':
        return people[0], verb, people[1]
    if method == 'nearest':
        previous = [w for w in tokens[:tokens.index(verb)] if w in names]
        if not previous:
            return None
        return previous[-1], verb, next(w for w in people if w != previous[-1])
    raise ValueError('unknown method')


def role_test(model, method):
    accuracy = [0]*6
    wrong = omitted = 0
    for _, *verbs in TOPICS:
        for word in verbs:
            for a, b in (NAMES, NAMES[::-1]):
                for i, text in enumerate(holdout(a, word, b)):
                    pred = read(model, method, text, word)
                    if pred != read(model, method, text, word, NAMES[::-1]):
                        raise ArithmeticError('candidate order changed roles')
                    if pred is None:
                        omitted += 1
                    elif pred != (a, word, b):
                        wrong += 1
                    else:
                        accuracy[i] += 1
    if sum(accuracy)+wrong+omitted != 768:
        raise ArithmeticError('incomplete role trial')
    return dict(correct=sum(accuracy), wrong=wrong, abstain=omitted, by_form=accuracy)


def convert(model, method, case, index):
    if method == 'given':
        return case
    facts = []
    for a, verb, b in case.facts:
        text = holdout(a, verb, b)[index]
        value = read(model, method, text, verb)
        if value is None:
            # Unknown observation does not license a closed-world 'open' conclusion.
            return None
        facts.append(value)
    return Case(case.rules, tuple(facts), case.negative)


def pipeline(reader, word_model, score, method):
    predictions, gold = [], []
    missing = 0
    for _, case, label in scenes():
        for i in range(6):
            parsed = convert(reader, method, case, i)
            missing += parsed is None
            pred = None if parsed is None else infer(parsed, word_model.counts, score).decision
            predictions.append(pred)
            gold.append(label)
    return dict(**summary(predictions, gold), parse_abstain=missing)


def study(model, reader):
    score = Similarity(model.vector)
    methods = ('first', 'nearest', 'learned', 'discover')
    roles = {m: role_test(reader, m) for m in methods}
    comparisons = {m: pipeline(reader, model, score, m) for m in (*methods, 'given')}
    wins = (roles['learned']['correct'] > roles['first']['correct']
            and roles['learned']['correct'] >= roles['nearest']['correct'])
    return dict(de=DE_PIN, sha256=sha256(reader.pack()).hexdigest(), bytes=len(reader.pack()),
                masks=reader.masks, wins=wins, roles=roles, pipeline=comparisons, payload=model.payload)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('stage', choices=('fit', 'run', 'replay'))
    args = parser.parse_args()
    file, pin = args.out/'roles.vw', args.out/'roles.sha256'
    if args.stage == 'fit':
        samples = list(lessons())
        if len(set(samples)) != 96:
            raise ArithmeticError('unexpected training inputs')
        raw = RoleReader.fit(samples).pack()
        with file.open('xb') as f:
            f.write(raw)
        with pin.open('x') as f:
            f.write(sha256(raw).hexdigest())
        return
    reader = RoleReader.load(file, pin.read_text())
    with Exact(args.out/'relations.safetensors', DE_PIN) as model:
        report = study(model, reader)
    emit(args.out/'roles.json', report, args.stage == 'replay')


if __name__ == '__main__':
    main()
