"""DW. Test fixed pairs of readers on two descriptions of a three-person event."""
import argparse
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from itertools import permutations, product
from pathlib import Path

from confirm11ds import dh, gates
from holdout11du import WORDS, triples as first
from matching11df import emit
from second11dw import triples as second


READERS = ('context', 'position')


@dataclass(frozen=True)
class Trial:
    form: int
    texts: tuple
    event: tuple
    third: str

    def questions(self):
        a, v, b = self.event
        for x, y in ((a, b), (a, self.third), (self.third, b)):
            rules = ((x, v, y, False), (x, 'helps', y, True))
            yield dh.request(dh.SCOPE, rules, False, self.texts)


def inventory(names):
    trials = []
    for v in WORDS:
        for a, b, c in permutations(names):
            pairs = zip(first(a, v, b, c), second(a, v, b, c), strict=True)
            for form, ((left, x, y), (right, u, w)) in enumerate(pairs):
                if (x, y) != (u, w) or x == y:
                    raise ValueError('incompatible event annotations')
                third, = set(names) - {x, y}
                trials.append(Trial(form, (left, right), (x, v, y), third))
    if (len(trials) != 864 or len({t for row in trials for t in row.texts}) != 1728
            or Counter(r.form for r in trials) != dict.fromkeys(range(12), 72)):
        raise ArithmeticError('incomplete DW inventory')
    return trials


def single(reader, trial, side):
    """Diagnose the selected directed event without a gate or inference table."""
    a, _, b = trial.event
    results = [reader.discover(trial.texts[side], tuple(sorted(pair)))
               for pair in ((a, b), (a, trial.third), (trial.third, b))]
    found = [e for e in results if e is not None]
    if len(found) > 1:
        raise ArithmeticError('reader selected multiple candidate pairs')
    return found[0] if found else None


def votes(left, right, counts, texts, gate, questions):
    from vibeweights.triad11du import Duet
    reader = Duet(left, right, texts)
    expert = dh.EventExpert(dh.INSTANCE, dh.SCOPE, reader.reader.roles, counts,
                            dh.Book(dh.SCOPE, {}), reader, gate)
    env = dh.Environment([expert], {})
    return tuple(dh.hypothesis(env, query) for query in questions)


def controls(row, incident, packet):
    a, v, b = row.event
    left, right = row.texts

    def swap(text, x, y):
        return ' '.join({x: y, y: x}.get(t, t) for t in text.split())

    for key in ('shared', 'removed', 'restored', 'other'):
        yield key, row, packet[key]
    # Sign the altered texts afresh. Otherwise a digest mismatch could hide
    # a reader that ignores the second account or misassigns its participants.
    altered = {
        'reversed': (left, swap(right, a, b)),
        'different_verb': (left, right.replace(v, WORDS[1])),
        'extra_action': (left, right + ' and ' + WORDS[1] + ' me'),
        # Both witnesses now name the outsider as recipient. Keep the true
        # event and all three original queries fixed, including the false claim.
        'common_false': tuple(swap(t, b, row.third) for t in row.texts),
    }
    for key, texts in altered.items():
        yield key, Trial(row.form, texts, row.event, row.third), gates(texts, incident)['agree']


def tally(answers):
    """Only the first query has evidential support. Class 2 is still a proposal."""
    yes = sum(x == 0 for x, _, _ in answers)
    misses = sum(x is None for x, _, _ in answers)
    wrong = len(answers) - yes - misses
    outsiders = sum(x is not None for _, y, z in answers for x in (y, z))
    return dict(correct=yes, missed=misses, wrong_direction_or_class=wrong,
                false_pair=outsiders, errors=wrong+outsiders,
                complete=answers.count((0, None, None)),
                pin=sha256(repr(answers).encode()).hexdigest())


def check_control(key, values, reference):
    if key == 'restored' and values != reference:
        raise ArithmeticError('restoration drift')
    if key in ('shared', 'removed', 'other', 'different_verb', 'extra_action'):
        if any(v is not None for v in values):
            raise ArithmeticError('invalid evidence accepted')


def run(models, counts, trials):
    arms = tuple(product(READERS, repeat=2))
    decisions = {k: [] for k in arms}
    probes = {k: {} for k in arms}
    diagnostics = {k: Counter() for k in arms}
    individuals = {(reader, side): Counter() for reader in READERS for side in range(2)}
    for index, row in enumerate(trials):
        incident = f'dw.{index}'
        packet = gates(row.texts, incident)
        queries = tuple(row.questions())
        events = {}
        for (reader, side), stats in individuals.items():
            value = single(models[reader], row, side)
            events[reader, side] = value
            stats['miss' if value is None else 'correct' if value == row.event else 'wrong'] += 1
        # The first twelve rows are fixed before evaluation: verb zero,
        # identity permutation, every template. Never select by model outcome.
        checks = list(controls(row, incident, packet)) if index < 12 else []
        for arm in arms:
            l, r = arm
            x, y = events[l, 0], events[r, 1]
            status = ('missing' if x is None or y is None else 'disagree' if x != y
                      else 'agree_correct' if x == row.event else 'agree_wrong')
            diagnostics[arm][status] += 1
            base = votes(models[l], models[r], counts, row.texts, packet['agree'], queries)
            if any(v is not None for v in base) and (x is None or x != y):
                raise ArithmeticError('host proposed without single-reader agreement')
            decisions[arm].append(base)
            for key, case, gate in checks:
                values = votes(models[l], models[r], counts, case.texts, gate, case.questions())
                check_control(key, values, base)
                probes[arm].setdefault(key, []).append(values)

    report = {}
    invocations = 0
    for arm, answers in decisions.items():
        measured = {}
        invocations += 3*len(answers)
        for key, results in probes[arm].items():
            invocations += 3*len(results)
            measured[key] = dict(proposals=sum(v is not None for group in results for v in group),
                                 cases=len(results), active=sum(any(v is not None for v in group)
                                                                for group in results))
            if key == 'common_false':
                measured[key]['false_confirmations'] = sum(y == 0 for _, y, _ in results)
                measured[key]['against_truth'] = tally(results)
        report['/'.join(arm)] = dict(**tally(answers), agreement=diagnostics[arm],
                                     by_form=[tally(answers[j::12]) for j in range(12)],
                                     controls=measured)
    return dict(templates=12, verbs=len(WORDS), permutations=6, paired_cases=len(trials),
                inventory=sha256(repr(trials).encode()).hexdigest(), arms=report,
                single={f'{name}/{side}': row for (name, side), row in individuals.items()},
                invocations=invocations, published=0)


def study(root: Path):
    from study11du import NAMES, counts, observers
    return run(observers(root), counts(root), inventory(NAMES))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('--replay', action='store_true')
    args = parser.parse_args()
    emit(args.out/'paired.json', study(args.out), args.replay)
