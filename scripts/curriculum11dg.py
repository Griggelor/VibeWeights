"""Did two independently requested labels repair a role gap in new statements?"""
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import argparse
import json

import roles11dg as lab
from matching11df import summary, DE_PIN, emit
from transfer11dg import lessons, fresh
from vibeweights.curriculum11dg import Offer, Curriculum
from vibeweights.exact11de import Exact
from vibeweights.open11df import Case, Similarity, infer
from vibeweights.roles11dg import RoleReader
from vibeweights.tensor11cn import parse_json


def material():
    offers = {}
    verbs = [v for row in lab.TRAIN for v in row[2:4]]
    for i, v in enumerate(verbs):
        a, b = ('Nora', 'Jan') if i % 2 else ('Jan', 'Nora')
        text = lessons(a, v, b)[i]
        offers[Offer(text, ('Jan', 'Nora'))] = (a, v, b)
    return offers


def fit(root):
    root.mkdir(exist_ok=False)
    base = Curriculum(lab.lessons())
    if sha256(base.model.pack()).hexdigest() != '04349e68d4eb57d351d679c3db600ff2aa9c360a8f0af7c1a32552d3d8b38c26':
        raise ArithmeticError('parent mismatch')
    labels = material()
    pool = tuple(labels)
    states, log = {'base': base}, []
    current = base
    for i in range(2):
        question = current.ask(pool)
        if question is None or question != current.ask(pool[::-1]):
            raise ArithmeticError('no stable question')
        current = current.revise(question, labels[question], pool)
        log.append(pool.index(question))
        states[['one', 'chosen'][i]] = current
    if current.ask(pool) is not None:
        raise ArithmeticError('remaining inquiry')
    for i, pair in enumerate(combinations(pool, 2)):
        child = base
        for offer in pair:
            child = child.revise(offer, labels[offer], pool)
        states[f'random{i}'] = child
    full = base
    for offer in pool:
        full = full.revise(offer, labels[offer], pool)
    states['full'] = full
    for i, index in enumerate(log):
        question = pool[index]
        a, v, b = labels[question]
        states[f'only{i}'] = base.revise(question, labels[question], pool)
        try:
            states[f'false{i}'] = base.revise(question, (b, v, a), pool)
        except ValueError:
            pass
    files = {}
    for key, state in states.items():
        raw = state.model.pack()
        files[key] = sha256(raw).hexdigest()
        with (root/(key+'.vw')).open('xb') as f:
            f.write(raw)
    if files['only0'] != files['one']:
        raise ArithmeticError('withdrawal changed remaining lesson')
    with (root/'index.json').open('x') as f:
        json.dump(dict(questions=log, files=files), f, sort_keys=True)


def readings(reader, forms):
    values = []
    for _, *verbs in lab.TOPICS:
        for v in verbs:
            for a, b in (lab.NAMES, lab.NAMES[::-1]):
                for text in forms(a, v, b):
                    found = reader.discover(text, lab.NAMES)
                    values.append(0 if found is None else 1 if found == (a, v, b) else 2)
    return values


def compare(reader, previous):
    values = readings(reader, fresh)
    old = readings(reader, lab.holdout)
    return dict(correct=values.count(1), wrong=values.count(2), abstain=values.count(0),
                old_correct=old.count(1), old_lost=sum(
                    v == 1 and w != 1 for v, w in zip(previous, old, strict=True)))


def pipeline(reader, model, score):
    pred, gold = [], []
    missing = 0
    for _, c, y in lab.scenes():
        for i in range(8):
            facts = tuple(reader.discover(fresh(a, v, b)[i], lab.NAMES) for a, v, b in c.facts)
            gold.append(y)
            if None in facts:
                pred.append(None)
                missing += 1
            else:
                pred.append(infer(Case(c.rules, facts, c.negative), model.counts, score).decision)
    return dict(**summary(pred, gold), parse_abstain=missing)


def study(root, model):
    index = parse_json((root/'index.json').read_bytes())
    # No paths supplied by the manifest. Each file has an expected local name.
    required = {'base', 'one', 'chosen', 'only0', 'only1', 'full'} | {f'random{i}' for i in range(28)}
    if not required <= index['files'].keys() <= required | {'false0', 'false1'}:
        raise ValueError('incomplete role trial')
    readers = {k: RoleReader.load(root/(k+'.vw'), pin) for k, pin in index['files'].items()}
    previous = readings(readers['base'], lab.holdout)
    comparisons = {k: compare(r, previous) for k, r in readers.items() if not k.startswith('random')}
    control = [compare(readers[f'random{i}'], previous) for i in range(28)]
    score = Similarity(model.vector)
    pipeline_stats = {k: pipeline(readers[k], model, score) for k in ('base', 'chosen', 'full')}
    average = sum(r['correct'] for r in control)/len(control)
    result = comparisons['chosen']
    wins = (result['correct'] > max(average, comparisons['base']['correct'])
            and not result['old_lost'] and not result['wrong'])
    return dict(de=DE_PIN, questions=index['questions'], roles=comparisons, pipeline=pipeline_stats,
                random_mean=average, random_pairs=len(control),
                random_equal_or_better=sum(r['correct'] >= result['correct'] for r in control),
                pins={k: index['files'][k] for k in comparisons}, wins=wins)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('stage', choices=('fit', 'run', 'replay'))
    args = parser.parse_args()
    root = args.out/'curriculum'
    if args.stage == 'fit':
        fit(root)
    else:
        with Exact(args.out/'relations.safetensors', DE_PIN) as model:
            report = study(root, model)
        emit(args.out/'curriculum.json', report, args.stage == 'replay')


if __name__ == '__main__':
    main()
