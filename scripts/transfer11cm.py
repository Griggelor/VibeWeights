"""End-to-end demonstration. The teacher provides only end states, then goes away."""
import argparse
from hashlib import sha256
from itertools import permutations, product
import json
from pathlib import Path

import numpy as np

import align11cl as cl
import core11cg as lab
import diagnose11cj as cj
from vibeweights import challenge11ck as ck
from vibeweights import core11cg as cg
from vibeweights.audit11cm import Auditor


def adopt(facts, kernel, source, expected, teacher):
    decision = Auditor(kernel, source, expected).evaluate(teacher)
    if decision.kernel is None:
        raise ValueError('transfer declined: '+decision.status)
    aligned = decision.kernel
    digest = sha256(aligned).hexdigest()
    base = cg.assimilate(facts, aligned, source, digest)
    return base, aligned, digest, decision.transcript


def revise(base, source, kernel, digest, head, observe, order):
    facts, core = cg.load(base, source)
    probe = ck.search(cg.recall(facts)[0], core)
    if probe is None:
        raise ValueError('no separating probe')
    _, vehicles, routes = ck.schedule(probe, order)
    readings = observe(vehicles, routes)
    revision = ck.propose(base, source, order, readings, head)
    if revision is None:
        raise ValueError('unconfirmed observations')
    edited = ck.rebuild(base, source, kernel, digest, revision)
    rollback = ck.rebuild(base, source, kernel, digest, revision,
                          withdraw=tuple(i for i, _ in revision.updates))
    if rollback != base:
        raise AssertionError('rollback mismatch')
    return edited, revision, probe, readings


def demo(orientation):
    source, kernel, head = cj.inputs()
    states, commands = list(product(permutations(range(4)), permutations(range(2))))[orientation]
    seed = 959001
    positions, switches = lab.private_world(seed)
    facts = lab.learn_facts(seed, positions, switches)
    base, aligned, digest, log = adopt(facts, kernel, source, lab.EXAMPLE,
                                       cl.examiner(cl.external(states, commands)))
    if cg.weights(facts, cg.FACTS) != cg.weights(cg.load(base, source)[0], cg.FACTS):
        raise AssertionError('fact weights changed during adoption')

    starts = np.array(states)[lab.TO_POSITION[positions]]
    actual = lab.TO_SWITCH[switches].copy()
    changed = [1, 3, 11, 18, 19, 26, 31]
    actual[changed] ^= 1

    def trace(vehicles, routes):
        physical = lab.oracle(starts, np.array(commands)[actual], vehicles, routes)
        return np.argsort(states)[cg.POSITION[physical]]

    rng = np.random.default_rng(seed)
    edited, revision, probe, readings = revise(
        base, source, aligned, digest, head, lambda v, r: trace(v, r)[:, -1], rng.permutation(32))
    exam = cj.tasks(rng, 128, 27)
    expected = trace(*exam)
    previous = cg.predict(base, source, *exam)
    isolated = lab.isolated(edited, source, [exam])
    if (not np.array_equal(isolated['outputs'][0][1], expected)
            or [i for i, _ in revision.updates] != changed):
        raise AssertionError('incorrect diagnosis or lost behavior')
    report = dict(orientation=orientation, source=source, source_kernel=lab.EXAMPLE,
                  aligned_kernel=digest, observations=log, pair_pattern=probe.pattern,
                  hypothesis_calls=len(readings), edits=revision.updates, packet=cj.PACKET,
                  base=revision.base, revised=isolated['sha256'],
                  trajectories=128, previous_exact=int((previous == expected).all(axis=1).sum()),
                  revised_exact=128, rollback=True)
    return report, base, edited


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--orientation', type=int, default=0, choices=range(48))
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        parser.error('output already exists')
    report, base, edited = demo(args.orientation)
    args.out.mkdir(parents=True)
    for name, data in [('initial.cg', base), ('revised.cg', edited)]:
        with (args.out/name).open('xb') as f:
            f.write(data)
    with (args.out/'report.json').open('x') as out:
        json.dump(report, out, sort_keys=True, indent=2)
        out.write('\n')
    print(report)


if __name__ == '__main__':
    main()
