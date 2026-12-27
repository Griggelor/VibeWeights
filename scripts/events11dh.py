"""DH3: unvalidated hypotheses from fresh DG2 observations and scoped DH2 testimony."""
import argparse
from hashlib import sha256
from pathlib import Path

from clarify11dh import SCOPE
from matching11df import DE_PIN, emit, summary
from scenes11df import scenes, ambiguous
from transfer11dg import fresh
from vibeweights.environment import Environment, Limits
from vibeweights.event11dh import EventExpert, request
from vibeweights.exact11de import Exact
from vibeweights.feedback11dh import Book
from vibeweights.roles11dg import RoleReader
from vibeweights.tensor11cn import parse_json


EVIDENCE = '8c4cf5b8ca91a4fd11030eb62af8ea2f6dea1dec8bfe37e17e61415c58e02f6d'
READER = '53a71b42697b80f7f0b46ab091d232e7a960a1ec536579a22db13d6b1861cccf'
FULL = '24c0116e1ea24f4e9fbce88cce50c9e5a97629440367d6e3e7b332eb8c77f508'
EMPTY = '5869377d52d3ac5204b8beb41ef650f7ba94094145f5f342b6c05952d074cda9'
GOAL = (SCOPE, 'dh.conclusion')
INSTANCE = 'dh3'


def observation(case, index):
    texts = tuple(fresh(a, verb, b)[index] for a, verb, b in case.facts)
    return request(SCOPE, case.rules, case.negative, texts)


def hypothesis(env, inputs, foreign=False):
    result = env.run(inputs, GOAL, limits=Limits(probes=int(foreign)))
    signal, = inputs
    unchanged = [dict(scope=signal.scope, topic=signal.topic, values=signal.values)]
    if (result['status'] != 'STAGNATION' or result['faults'] or result['value'] is not None
            or result['facts'] != unchanged or result['steps'] != int(not foreign)
            or result['probes'] != int(foreign)):
        raise ArithmeticError('unexpected publication, fault or activation')
    proposals = result['hypotheses']
    if not proposals:
        return None
    if len(proposals) != 1 or foreign:
        raise ArithmeticError('unexpected proposal count')
    proposal = proposals[0]
    value, = proposal['values']
    if (type(value) is not int or value not in range(4)
            or proposal != dict(scope=SCOPE, topic=GOAL[1], source=INSTANCE, values=(value,))):
        raise ArithmeticError('unexpected expert response')
    return value


def controls(env):
    rules = (('Al', 'helps', 'Bo', False), ('Al', 'calls', 'Bo', True))
    plain = ('Al helps Bo',)
    if hypothesis(env, request(SCOPE, rules, False, plain)) != 0:
        raise ArithmeticError('literal positive control failed')
    hypothesis(env, request('elsewhere', rules, False, plain), foreign=True)
    blocked = ('Al never helps Bo', 'Al hardly ever helps Bo', 'If Al helps Bo',
               'Al no longer helps Bo', 'Al does not help Bo', 'Bo helps Al and calls Al')
    for text in blocked:
        if hypothesis(env, request(SCOPE, rules, False, (text,))) is not None:
            raise ArithmeticError('unsupported statement produced a hypothesis')
    return dict(positive=1, foreign_probes=1, abstentions=len(blocked))


def check(votes, gold, expected):
    row = summary(votes, gold)
    row['polar'] = sum(v in (0, 1) for v in votes)
    target = (454, 160, 570) if expected == FULL else (384, 96, 640)
    if ((row['correct'], row['polar'], row['abstain']) != target
            or row['wrong'] or row['digest'] != expected):
        raise ArithmeticError(f'unexpected DH3 decisions {row}')
    return row


def study(reader, counts, book, selected):
    if (len(selected) != 16 or len(set(selected)) != 16 or book.scope != SCOPE
            or sha256(book.pack()).hexdigest() != EVIDENCE or sha256(reader.pack()).hexdigest() != READER
            or any(book.resolve(pair) is None for pair in selected)):
        raise ValueError('incomplete or incompatible saved experiment')

    def system(snapshot):
        return Environment([EventExpert(INSTANCE, SCOPE, reader, counts, snapshot)], {})

    env = system(book)
    _, cases, gold = zip(*scenes())
    probes = tuple(ambiguous())
    if len(set(cases)) != 1024 or len(probes) != 16:
        raise ValueError('unexpected inventory')
    forms = []
    for i in range(8):
        batch = [observation(case, i) for case in cases]
        votes = [hypothesis(env, inputs) for inputs in batch]
        row = check(votes, gold, FULL)
        row['ambiguous_answered'] = sum(hypothesis(env, observation(case, i)) is not None
                                        for case in probes)
        if row['ambiguous_answered']:
            raise ArithmeticError('answered an ambiguous observation')
        forms.append(row)
        if i == 0:
            baseline, inputs0 = votes, batch

    def withdrawal(snapshot):
        changed = system(snapshot)
        predictions = [hypothesis(changed, inputs) for inputs in inputs0]
        if any(v is not None and v != old for v, old in zip(predictions, baseline, strict=True)):
            raise ArithmeticError('withdrawal changed or introduced an answer')
        return predictions

    losses = []
    remaining = book
    for pair in selected:
        child = book.withdraw(SCOPE, 'a', pair)
        after = withdrawal(child)
        losses.append(dict(pair=pair, lost=after.count(None)-baseline.count(None),
                           polar_lost=160-sum(v in (0, 1) for v in after)))
        restored = child.tell(SCOPE, 'a', pair, book.resolve(pair))
        replay = system(restored)
        if (restored.pack() != book.pack()
                or [hypothesis(replay, inputs) for inputs in inputs0] != baseline):
            raise ArithmeticError('restoration drift')
        remaining = remaining.withdraw(SCOPE, 'a', pair)
    empty = check(withdrawal(remaining), gold, EMPTY)
    return dict(de=DE_PIN, evidence=EVIDENCE, reader=READER, cases=len(cases), forms=forms,
                ambiguous_per_form=len(probes), published=0, controls=controls(env),
                withdrawn=empty, single=losses, restored=len(losses))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('--replay', action='store_true')
    args = parser.parse_args()
    root = args.out
    prior = parse_json((root/'invariant.json').read_bytes())
    if prior['de'] != DE_PIN or prior['evidence'] != EVIDENCE:
        raise ValueError('unexpected DH2 provenance')
    selected = tuple(tuple(p) for p in prior['selected'])
    book = Book.load(root/'evidence.json', EVIDENCE)
    reader = RoleReader.load(root/'curriculum/chosen.vw', READER)
    with Exact(root/'relations.safetensors', DE_PIN) as model:
        report = study(reader, model.counts, book, selected)
    emit(root/'events.json', report, args.replay)


if __name__ == '__main__':
    main()
