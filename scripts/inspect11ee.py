"""PT11EE. Compare two reports with and without a simulated independent sensor."""
import argparse
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

import paired11dw as dw
import study11du as du
from vibeweights.observe11ee import ObservationGate, Observations


def restart(stream, directory):
    path = directory / 'snapshot'
    raw = stream.pack()
    path.write_bytes(raw)
    return Observations.load(path, sha256(raw).hexdigest())


def study(root):
    reader, counts = du.observers(root)['context'], du.counts(root)
    rows = dw.inventory(du.NAMES)
    world = du.dh.SCOPE
    source = 'camera'
    base = Observations(world, source, ('independent',))
    results = {}

    def vote(key, row, pair, stream=None):
        gate = pair if stream is None else ObservationGate(pair, stream, source)
        answers = dw.votes(reader, reader, counts, row.texts, gate, row.questions())
        results.setdefault(key, []).append(answers)
        return answers

    with TemporaryDirectory() as tmp:
        for i, row in enumerate(rows):
            incident = f'dw.{i}'
            packet = dw.gates(row.texts, incident)
            pair = packet['agree']
            # Stand-in for a sensor with perfect access to the annotated event.
            seen = base.record(world, incident, 1, row.event)
            plain = vote('pair', row, pair)
            checked = vote('observed', row, pair, seen)
            if checked not in (plain, (None,)*3) or plain[0] == 0 and checked[0] != 0:
                raise ArithmeticError('lost correct proposal or introduced new answer')
            if i >= 12:
                continue
            a, verb, b = row.event
            for key, case, gate in dw.controls(row, incident, packet):
                values = vote(key, case, gate, seen)
                if values != (checked if key == 'restored' else (None,)*3):
                    raise ArithmeticError(f'unexpected control: {key}')
                if key == 'common_false':
                    original = vote('false_pair_only', case, gate)
                    bad = base.record(world, incident, 1, (a, verb, row.third))
                    same_error = vote('false_sensor_too', case, gate, bad)
                    if original != same_error:
                        raise ArithmeticError('failed to reproduce correlated error')
            corrected = seen.record(world, incident, 2, (b, verb, a))
            later = corrected.record(world, 'unrelated', 1, row.event)
            fixed = later.record(world, incident, 3, row.event)
            removed = fixed.record(world, incident, 4, None)
            resumed = restart(removed, Path(tmp)).record(world, incident, 5, row.event)
            for key, stream in (
                ('wrong_direction', corrected), ('intervening', later),
                ('wrong_verb', base.record(world, incident, 1, (a, dw.WORDS[1], b))),
                ('other_incident', base.record(world, 'other', 1, row.event)),
                ('overlap_a', replace(seen, roots=('unique', 'observation.a'))),
                ('overlap_b', replace(seen, roots=('observation.b', 'unique'))),
                ('withdrawn', removed), ('restart_withdrawn', restart(removed, Path(tmp))),
                ('corrected', fixed), ('resumed', resumed),
                ('restart_active', restart(resumed, Path(tmp))),
            ):
                target = checked if key in ('corrected', 'resumed', 'restart_active') else (None,)*3
                if vote(key, row, pair, stream) != target:
                    raise ArithmeticError(f'observation drift: {key}')
    arms = {k: dict(cases=len(group), **dw.tally(group),
                    false_confirmations=sum(y == 0 for _, y, _ in group))
            for k, group in results.items()}
    if not arms['false_pair_only']['false_confirmations'] or not arms['observed']['complete']:
        raise ArithmeticError('empty positive control')
    return dict(arms=arms, invocations=3*sum(map(len, results.values())), published=0,
                inventory=sha256(repr(rows).encode()).hexdigest(), reader='context/context',
                observation='simulated structured event from annotation or specified fault')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('stage', choices=['run', 'replay'])
    args = parser.parse_args()
    du.lab.emit(args.out/'observed.json', study(args.out), args.stage == 'replay')
