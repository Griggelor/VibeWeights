"""Blinded coding trial for all 48 orientations. The examiner alone owns physical semantics."""
import argparse
from base64 import b64decode
from collections import Counter
from hashlib import sha256
from itertools import permutations, product
import json
from pathlib import Path

import numpy as np

import core11cg as lab
from vibeweights import align11cl as align
from vibeweights import core11cg as cg

SHIFTS = (1, 2, 3)


def inputs():
    source = lab.reference()[32800]
    kernel = b64decode(json.loads(lab.EVIDENCE.read_bytes())['kernel32800'], validate=True)
    core = align.read_kernel(kernel, source, lab.EXAMPLE)
    return source, kernel, core


def external(states, commands):
    # Derive the hidden physical world independently from the imported weights.
    table = np.empty((4, 2), dtype=int)
    for i, start in enumerate(states):
        for j, action in enumerate(commands):
            end = (start+1) % 4 if not action else (1, 0, 2, 3)[start]
            table[i, j] = states.index(end)
    return table


def examiner(table):
    def answer(start, commands):
        for c in commands:
            start = table[start, c]
        return int(start)
    return answer


def local_prior():
    any_table = ((np.arange(4**8)[:, None] // (4**np.arange(8))) % 4).reshape(-1, 4, 2)
    reversible = np.array(list(product(permutations(range(4)), repeat=2))).transpose(0, 2, 1)
    return any_table, reversible


def possibilities(bank, log):
    remaining = bank
    for index, value, _ in log:
        predictions = align.endpoints(remaining, *align.QUERIES[index])
        remaining = remaining[predictions == value]
    if not len(remaining):
        raise AssertionError('missing real world')
    return [len(remaining), int((remaining == remaining[0]).all(axis=0).sum())]


def outside(table, predictions, library):
    result = Counter()
    for i, j in np.ndindex(4, 2):
        for shift in SHIFTS:
            alternate = table.copy()
            alternate[i, j] = (table[i, j]+shift) % 4
            fit = align.calibrate(predictions, examiner(alternate))
            result['trials'] += 1
            if fit.choice is None:
                result['unresolved'] += 1
            else:
                result['unique'] += 1
                if np.array_equal(library[fit.choice], alternate):
                    result['correct'] += 1
                else:
                    result['false'] += 1
                    result['full_audit_rejected'] += 1
    return dict(result)


def line(i, label, material, library, predictions, priors):
    states, commands = label
    source, kernel, core = material
    table = external(states, commands)
    ask = examiner(table)
    active = align.calibrate(predictions, ask)
    random = align.calibrate(predictions, ask, rng=np.random.default_rng(885000+i))
    stats = dict(id=i, states=states, commands=commands, active=active.log, random=random.log,
                 unassisted_steps=int((table == align.observe_steps(core)).sum()),
                 unconstrained=possibilities(priors[0], active.log),
                 reversible=possibilities(priors[1], active.log),
                 random_exact=random.choice is not None and np.array_equal(library[random.choice], table),
                 shifted=outside(table, predictions, library), exact=False)
    if active.choice is None:
        return stats
    adapted = align.transplant(kernel, source, lab.EXAMPLE, active.log)
    digest = sha256(adapted).hexdigest()
    rng = np.random.default_rng(855000+i)
    vehicles, routes = np.arange(32).repeat(4), rng.integers(32, size=(128, 57))
    # Fact training is independent of the hidden rule orientation.
    own_start, own_commands = lab.private_world(855000+i)
    facts = lab.learn_facts(855000+i, own_start, own_commands)
    pos, switch = lab.TO_POSITION[own_start], lab.TO_SWITCH[own_commands]
    actual_start, actual_switch = np.array(states)[pos], np.array(commands)[switch]
    truth = lab.oracle(actual_start, actual_switch, vehicles, routes)
    expected = np.argsort(states)[cg.POSITION[truth]]
    recipient = cg.assimilate(facts, adapted, source, digest)
    restored, adopted = cg.load(recipient, source)
    if cg.weights(facts, cg.FACTS) != cg.weights(restored, cg.FACTS):
        raise AssertionError('facts modified')
    restarted = lab.isolated(recipient, source, [(vehicles, routes)])
    if restarted['facts'] != [pos.tolist(), switch.tolist()]:
        raise AssertionError('fact misread')
    table_prediction = cg.follow((pos, switch), vehicles, routes,
                                 lambda s, c: library[active.choice, s, c])
    actual = np.asarray(restarted['outputs'][0][1])
    if not np.array_equal(actual, table_prediction):
        raise AssertionError('weight transfer differs from table control')
    raw = cg.follow((pos, switch), vehicles, routes, lambda s, c: cg.transition(core, s, c))
    stats.update(aligned_sha256=digest, model_sha256=restarted['sha256'],
                 exact=np.array_equal(align.observe_steps(adopted), table),
                 step_hits=int((align.observe_steps(adopted) == table).sum()),
                 traces=int((actual == expected).all(axis=1).sum()),
                 raw_traces=int((raw == expected).all(axis=1).sum()))
    return stats


def run():
    material = inputs()
    library = align.conjugates(align.observe_steps(material[-1]))
    predictions = align.prepare(library)
    priors = local_prior()
    labels = product(permutations(range(4)), permutations(range(2)))
    rows = [line(i, tag, material, library, predictions, priors) for i, tag in enumerate(labels)]
    shifts = Counter()
    for row in rows:
        shifts.update(row['shifted'])
    exact = sum(r['exact'] for r in rows)
    resolved = sum('aligned_sha256' in r for r in rows)
    totals = dict(orientations=len(rows), exact=exact, resolved=resolved, random=sum(r['random_exact'] for r in rows),
                  requests=sum(len(r['active']) for r in rows), random_requests=sum(len(r['random']) for r in rows),
                  questions=dict(Counter(len(r['active']) for r in rows)), outside=dict(shifts),
                  traces=sum(r.get('traces', 0) for r in rows), raw_traces=sum(r.get('raw_traces', 0) for r in rows),
                  steps=sum(r.get('step_hits', 0) for r in rows),
                  raw_steps=sum(r['unassisted_steps'] for r in rows))
    if (len(rows) != 48 or len({r['aligned_sha256'] for r in rows if 'aligned_sha256' in r}) != resolved
            or shifts['trials'] != 1152):
        raise AssertionError('incomplete trial or repeated orientation')
    passed = (exact == resolved and exact >= .95*48 and totals['traces'] == 128*exact
              and totals['steps'] == 8*exact)
    return dict(kernel_sha256=lab.EXAMPLE, within_family_passed=passed, totals=totals, rows=rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        parser.error('output already exists')
    data = run()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open('x') as out:
        json.dump(data, out, sort_keys=True, separators=(',', ':'), allow_nan=False)
        out.write('\n')
    print(data['totals'])


if __name__ == '__main__':
    main()
