"""Evaluate the frozen veto, contextual fallback and detached word heads via DH3."""
import argparse
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path

from assign11dc import fit as rule_table
import events11dh as dh
import gaps11dm as dm
from matching11df import emit
import teach11do as teach
from vibeweights.assurance11do import Guarded, Veto
from vibeweights.reader11dm import Decision, Reader


PIN = 'f31151783707910a1593a01f09df4b5d49e5ca9592152a39a7b5b9beb0b4e5ce'
NAMES = ('Hugo', 'Vera')


def digest(values):
    return sha256(repr(values).encode()).hexdigest()


@dataclass(frozen=True)
class Report:
    pair: int
    form: int
    kind: str
    text: str
    event: tuple

    @property
    def gold(self):
        return self.event if self.kind == 'event' else None


def challenge(a, v, b, n):
    return (
        f'Beyond the {n} in town {a} quietly {v} the visitor called {b}',
        f'{a} kindly {v} the person named {b} beside the {n} outside',
        f'With the {n} in sight {a} often {v} the visitor called {b}',
        f'{a} gladly {v} the guest named {b} while the {n} remain',
        f'Beyond the {n} in town {a} quietly {v} the visitor while {b} is away',
        f'{a} kindly {v} the person behind {b} beside the {n} outside',
    )


def inventory(group):
    if group not in ('dm', 'dq', 'hard'):
        raise ValueError('unknown inventory')
    if group == 'dq':
        import transfer11dq as data
        names, size = NAMES, 2
    else:
        import holdout11dm as data
        names, size = dm.NAMES, 3
    rows = []
    for i, (v, n) in enumerate(data.WORDS):
        for a, b in (names, names[::-1]):
            if group == 'hard':
                items = challenge(a, v, b, n)
                kinds = ('event',)*4+('bystander',)*2
            else:
                items = data.positives(a, v, b, n)+data.unsafe(a, v, b, n)
                kinds = ('event',)*(4*size)+tuple(k for k in dm.KINDS for _ in range(size))
            for j, (text, kind) in enumerate(zip(items, kinds, strict=True)):
                rows.append(Report(i, j, kind, text, (a, v, b)))
    if len(set(r.text for r in rows)) != len(rows) or len(rows) != dict(dm=768, dq=384, hard=192)[group]:
        raise ArithmeticError('inventory drift')
    return names, rows


def issues(rows):
    for row in rows:
        a, v, b = row.event
        for reverse in (False, True):
            x, y = (b, a) if reverse else (a, b)
            other = 'helps' if v != 'helps' else 'calls'
            rules = ((x, v, y, False), (x, other, y, True))
            for negative in (False, True):
                expected = (2 if reverse else int(negative)) if row.gold else None
                yield dh.request(dh.SCOPE, rules, negative, (row.text,)), expected


def score(gold, answers):
    right, wrong = set(), set()
    absent = 0
    for i, (expected, answer) in enumerate(zip(gold, answers, strict=True)):
        if answer is not None:
            (right if answer == expected else wrong).add(i)
        elif expected is not None:
            absent += 1
    bad = sum(gold[i] is None for i in wrong)
    lost = absent+len(wrong)-bad
    return (dict(right=len(right), false=bad, wrong=len(wrong)-bad, absent=absent,
                 cost=4*len(wrong)+lost), right, wrong)


def better(old, new):
    return new[1] > old[1] and new[2] <= old[2]


def count(witnesses):
    return sum(w.calls for w in witnesses.values())


def evaluate(names, rows, models, roles, counts, witnesses):
    queries, target = zip(*issues(rows))
    book = dh.Book(dh.SCOPE, {})
    gold = [r.gold for r in rows]
    arms, readings, conclusions = {}, {}, {}
    samples, drops = [], []
    for key, model in models.items():
        before = count(witnesses)
        if key == 'original':
            decisions = [Decision(roles.discover(row.text, names), 'dg') for row in rows]
        else:
            decisions = [model.read(row.text, names) for row in rows]
        calls = count(witnesses)-before
        if calls != sum(d.used for d in decisions if d.path in ('unresolved', 'word')):
            raise ArithmeticError('unexplained access')
        answers = [d.event for d in decisions]
        reading = score(gold, answers)
        env = dh.Environment([dh.EventExpert(dh.INSTANCE, dh.SCOPE, roles, counts, book, model)], {})
        before = count(witnesses)
        votes = [dh.hypothesis(env, query) for query in queries]
        if count(witnesses)-before != 4*calls:
            raise ArithmeticError('host did not follow the observed choice')
        conclusion = score(target, votes)
        if key.startswith(('random', 'drop')):
            (samples if key.startswith('random') else drops).append(
                [reading[0]['cost'], conclusion[0]['cost']])
            continue
        readings[key] = reading
        conclusions[key] = conclusion
        by_form = Counter(rows[i].form for i in reading[2])
        by_pair = Counter(rows[i].pair for i in reading[2])
        arms[key] = dict(events=reading[0], host=conclusion[0],
                         paths=Counter(d.path for d in decisions), calls=calls, host_calls=4*calls,
                         bad_forms=by_form, bad_pairs=by_pair, bad_kinds=Counter(rows[i].kind for i in reading[2]),
                         missed_forms=Counter(r.form for r, d in zip(rows, answers, strict=True)
                                              if r.gold and not d),
                         false_polar=sum(votes[i] in (0, 1) for i in conclusion[2]),
                         events_pin=digest(answers), host_pin=digest(votes))
    for key, item in arms.items():
        item['benefit'] = {baseline: better(conclusions[baseline], conclusions[key])
                           for baseline in ('original', 'local', 'lesson', 'chosen')}
    if len(samples) != teach.SEEDS or len(drops) != teach.BUDGET:
        raise ArithmeticError('missing controls')
    if (arms['none']['events'] != score(gold, [None]*len(gold))[0]
            or arms['none']['host'] != score(target, [None]*len(target))[0]):
        raise ArithmeticError('failed abstention control')
    chosen = arms['chosen']
    total = sum(v[0] for v in samples)
    accepted = (chosen['events']['cost'] < arms['local']['events']['cost']
                and chosen['events']['cost']*len(samples) < total)
    for k in ('raw', 'stable'):
        arms[k]['supplement'] = all(better(readings[b], readings[k])
                                    and better(conclusions[b], conclusions[k])
                                    for b in ('chosen', 'lesson'))
    return dict(arms=arms, rows=len(rows), queries=len(target), inventory=digest(rows),
                decline=dict(events=score(gold, [None]*len(gold))[0],
                             host=score(target, [None]*len(target))[0]),
                random_costs=samples, withdraw_costs=drops, random_mean=total/len(samples),
                event_accept=accepted, host_accept=chosen['benefit']['local'],
                published=0, invocations=len(models)*len(target))


def study(root):
    if any((root/p).exists() for p in ('relations.safetensors', 'sparse.vw')):
        raise ValueError('source still present')
    data, heads = teach.load(root, PIN)
    roles, local, witnesses = dm.load(root)
    base = Reader(roles, local)
    chosen = heads['chosen']
    models = dict(original=None, none=Guarded(base, Veto(frozenset({'^'}))),
                  local=Guarded(base, Veto()),
                  lesson=Guarded(Reader(roles, local, lesson=dm.extra(roles)), chosen),
                  **{k: Guarded(Reader(roles, local, choice=v), chosen) for k, v in witnesses.items()},
                  **{k: Guarded(base, v) for k, v in heads.items()})
    retained = 0
    for text, expected in dm.prior():
        if models['chosen'].read(text, dm.dk.NAMES) != Decision(expected, 'local'):
            raise ArithmeticError('lost prior support')
        retained += 1
    if retained != 23088:
        raise ArithmeticError('unexpected prior size')
    counts = rule_table()
    results = {k: evaluate(*inventory(k), models, roles, counts, witnesses) for k in ('dm', 'dq', 'hard')}
    return dict(groups=results, retained=retained, index=PIN, chosen=data['pins']['chosen'],
                queries=data['queries'], protected=data['protected'], patterns=sorted(chosen.patterns),
                paths=len(models), calls={k: w.calls for k, w in witnesses.items()},
                reader=dm.READER, context=dm.LOCAL, raw=dm.dk.WORD, stable=dm.BOUNDS)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('stage', choices=('fit', 'run', 'replay'))
    args = parser.parse_args()
    if args.stage == 'fit':
        teach.fit(args.out)
    else:
        emit(args.out/'host.json', study(args.out), args.stage == 'replay')
