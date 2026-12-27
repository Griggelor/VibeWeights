"""Replay frozen DU through EA3 readers with a single optional registry policy."""
import argparse
from collections import Counter
from dataclasses import replace
from itertools import permutations
from pathlib import Path

from parallel11ea2 import du, dz, ea, reserve
from vibeweights.intake11ec import Intake


def previous(reader, cases):
    # EA3 used a caller-selected empty title list on fully named reports.
    manual = replace(reader.bound, occupations=frozenset())
    routes, gold, answers = Counter(), [], []
    for row, pair in du.expand(cases):
        event, route = reader.route(row.text, pair)
        if route == 'invalid' or event != manual.discover(row.text, pair):
            raise ArithmeticError('changed named decision')
        answers.append(event)
        routes[route] += 1
        gold.append(row.gold)
    return dict(reports=len(cases), routes=routes, score=du.lab.score(gold, answers)[0],
                pin=du.lab.digest(answers))


def contrasts(reader):
    paths, before = Counter(), Counter()
    for a, b, c in permutations(du.NAMES):
        for verb in ('salutes', 'comforts'):
            pair = a, b
            target = a, verb, b
            text = f'While {c} is away {a} {verb} {b}'
            incomplete = replace(reader.bound, registry=frozenset((c, b)))
            extra = replace(reader.bound, registry=reader.bound.registry | {'Lia'})
            checks = (
                ('absent', incomplete, text, None, 'invalid'),
                ('unused', extra, text, target, 'named'),
                ('missing_fourth', reader.bound, f'Lia and {c} watch while {a} {verb} {b}', None, 'invalid'),
                ('listed_fourth', extra, f'Lia and {c} watch while {a} {verb} {b}', None, 'invalid'),
                ('unknown_first', reader.bound, f'Lia and the cook watch while {a} {verb} {b}', None, 'invalid'),
                ('fourth_title', reader.bound, text+' near the cook', None, 'invalid'),
                ('anonymous', reader.bound, f'While the cook is away {a} {verb} {b}', target, 'anonymous'),
                ('attribute', reader.bound, f'With {b} as the captain and {c} as the cook it is the captain whom {a} {verb}', target, 'named'),
                ('role', reader.bound, f'{c} is not the cook and {a} {verb} {b}', None, 'operator'),
                ('action', reader.bound, f'While {c} is away {a} never {verb} {b}', None, 'operator'),
            )
            for key, bound, report, expected, route in checks:
                if bound.discover(report, pair) != expected:
                    before[key] += 1
                if Intake(bound).route(report, pair) != (expected, route):
                    raise ArithmeticError('input contract: '+key)
                paths[route] += 1
    return dict(routes=paths, previous_mismatches=before, checked=paths.total())


def study(root):
    base = du.observers(root)['context']
    linked = dz.Extension.load(root/'linked.dz', dz.PINS['linked'], base.model)
    reader = Intake(replace(base, model=ea.Open(linked, parallel=True, strict=True)))
    cases = du.reserve()[0]
    ea2 = reserve(False, set())
    checks = {name: previous(reader, rows) for name, rows in (
        ('du', cases), ('dw', du.reserve(True)[0]), ('dy', dz.reserve(False)[0]),
        ('dz', dz.reserve(True)[0]), ('ea', ea.pool(False)[0]),
        ('ea_control', ea.pool(True)[0]), ('ea2', ea2), ('ea2_control', reserve(True, set())))}
    titles = du.substitutions(cases, reader)
    if titles != du.substitutions(cases, reader.bound):
        raise ArithmeticError('changed anonymous decision')
    probes = contrasts(reader)
    queries, target = zip(*du.lab.issues([row for row, _ in du.expand(ea2)]))
    stats, pin = du.host(reader, du.counts(root), queries, target)
    if (stats[0]['right'] != 576 or stats[0]['cost'] != 192
            or pin != 'b46bd00277cd49af9421a736c4b49d0fcc31bdd77340bd242b671b592cb1b13c'):
        raise ArithmeticError('EA2 host regression')
    return dict(schema='vw-ec-1', pin=dz.PINS['linked'], named=checks, anonymous=titles,
                contrasts=probes, ea2_host=dict(score=stats[0], pin=pin, calls=len(queries)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('stage', choices=('run', 'replay'))
    args = parser.parse_args()
    du.lab.emit(args.out/'intake.json', study(args.out), args.stage == 'replay')
