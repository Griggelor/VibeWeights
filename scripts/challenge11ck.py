"""PT11CK. Find a distinguishing experiment, then challenge every answer independently."""
import argparse
from collections import Counter
import json
from pathlib import Path

import numpy as np

import core11cg as lab
import diagnose11cj as cj
from vibeweights import challenge11ck as ck
from vibeweights import core11cg as cg
from vibeweights.implication11ch import Head

CJ = lab.ROOT / 'docs/evidence/pt11/diagnose11cj/diagnose.json'
SERIES = (373000, 473000)
SIZES = (0, 1, 2, 4, 8, 16, 24, 32)
EMPTY = Head.from_votes([None]*4)


def corrupt(observations):
    """All transcripts differing in exactly one place, for four possible outcomes."""
    values = np.tile(observations, (len(observations)*3, 1))
    row = np.arange(len(values))
    values[row, row//3] = (values[row, row//3] + 1 + row%3) % 4
    return values


def reject_or_decode(probe, groups, answers, head, target):
    states = ck.decode(probe, groups, answers, head)
    correct = (states == target).all(axis=1)
    return int(correct.sum()), int((states[:, 0] == -1).sum())


def evaluate(seed, inputs, faults):
    source, kernel, head = inputs
    positions, switches = lab.private_world(seed)
    facts = lab.learn_facts(seed, positions, switches)
    base = cg.assimilate(facts, kernel, source, lab.EXAMPLE)
    _, core = cg.load(base, source)
    starts = cg.recall(facts)[0]
    pair = ck.search(starts, core)
    one = ck.search(starts, core, paired=False)
    if pair is None or one is None:
        raise AssertionError('no separating probe')
    flat = tuple(np.zeros_like(a) for a in core)
    if ck.search(starts, flat) is not None:
        raise AssertionError('unobservable system accepted')
    rng = np.random.default_rng(seed+710000)
    order = rng.permutation(32)
    groups, vehicles, routes = ck.schedule(pair, order)
    singles, solo, single_routes = ck.schedule(one, order)
    exam = cj.tasks(rng, 128, 23)
    before = cg.predict(base, source, *exam)[:, -1]
    stats = Counter()
    detail = []
    for changed in faults:
        external = switches.copy()
        external[list(changed)] ^= 1
        target = lab.TO_SWITCH[external]

        def observe(s, v=vehicles, r=routes):
            return lab.oracle(positions, s, v, r)[:, -1]

        answers = observe(external)
        direct = observe(external, solo, single_routes)
        stats['single_probe'] += reject_or_decode(one, singles, [direct], head, target)[0]
        stats['first_only'] += reject_or_decode(pair, groups[:16], [answers[:16]], head, target)[0]
        stats['direct'] += reject_or_decode(pair, groups, [answers], None, target)[0]
        stats['no_logic_reject'] += reject_or_decode(pair, groups, [answers], EMPTY, target)[1]
        stats['two_round_reject'] += reject_or_decode(pair, groups, corrupt(answers), head, target)[1]
        stats['single_probe_reject'] += reject_or_decode(one, singles, corrupt(direct), head, target)[1]
        stats['one_round_reject'] += reject_or_decode(
            pair, groups[:16], corrupt(answers[:16]), head, target)[1]

        # A coherent change to one switch can fool both rounds at once.
        misleading = external.copy()
        misleading[order[0]] ^= 1
        biased = observe(misleading)
        if (biased != answers).sum() != 2:
            raise AssertionError('unexpected perturbation')
        hit, blocked = reject_or_decode(pair, groups, [biased], head, target)
        stats['coherent_false'] += 1-hit-blocked
        revision = ck.propose(base, source, order, answers, head)
        if revision is None:
            raise AssertionError('rejected clean transcript')
        received = ck.rebuild(base, source, kernel, lab.EXAMPLE, revision)
        restarted = lab.isolated(received, source, [exam])
        actual = np.asarray(restarted['outputs'][0][1])[:, -1]
        truth = observe(external, *exam)
        right = actual == truth
        was = before == truth
        exact = (dict(revision.updates) == {int(i): int(target[i]) for i in changed}
                 and restarted['facts'] == [lab.TO_POSITION[positions].tolist(), target.tolist()])
        after, _ = cg.load(received, source)
        untouched = np.ones(64, dtype=bool)
        untouched[[32+i for i in changed]] = False
        protected = (after[0][untouched].tobytes() == facts[0][untouched].tobytes()
                     and all(a.tobytes() == b.tobytes() for a, b in zip(after[1:], facts[1:])))
        rollback = ck.rebuild(base, source, kernel, lab.EXAMPLE, revision, withdraw=changed)
        stats.update(episodes=1, exact=int(exact), protected=int(protected),
                     restored=int(rollback == base), answers=len(truth), before=int(was.sum()),
                     after=int(right.sum()), lost=int((was & ~right).sum()),
                     gained=int((right & ~was).sum()))
        if len(changed) > 1:
            # Remove the first cause but keep all other interventions.
            remaining = ck.rebuild(base, source, kernel, lab.EXAMPLE, revision, withdraw=changed[:1])
            expected = target.copy()
            expected[changed[0]] ^= 1
            keep = cg.recall(cg.load(remaining, source)[0])[1]
            stats.update(selective=1, retained=int(np.array_equal(keep, expected)))
        detail.append([len(changed), int(was.sum()), int(right.sum()), int((was & ~right).sum())])
    return dict(seed=seed, pair=vars(pair), single=vars(one), counts=stats, trials=detail)


def known_failures():
    data = json.loads(CJ.read_bytes())
    for series in data['results'].values():
        for row in series['rows']:
            faults = []
            for trial, group, arm, indices, raw, probes in row['false_accepts']:
                if arm == 'archive':
                    if group != 'double' or len(indices) != 2 or raw-1 not in indices:
                        raise ValueError('unexpected failure record')
                    faults.append(indices)
            if faults:
                yield row['seed'], faults


def summarize(rows, n):
    counts = Counter()
    for row in rows:
        counts.update(row['counts'])
    if (counts['episodes'] != n or counts['answers'] != 128*n or
            counts['after'] != counts['before']-counts['lost']+counts['gained'] or
            not 0 <= counts['lost'] <= counts['before'] <= 128*n or
            not 0 <= counts['gained'] <= 128*n-counts['before'] or
            not 0 <= counts['two_round_reject'] <= 96*n):
        raise ValueError('invalid report')
    criteria = dict(clean=counts['exact'] == n and counts['after'] == 128*n and not counts['lost'],
                    protected=counts['protected'] == counts['restored'] == n
                    and counts['selective'] == counts['retained'],
                    single_corruption=counts['two_round_reject'] == 96*n)
    return dict(criteria=criteria, counts=counts, rows=rows)


def run():
    inputs = cj.inputs()
    results = {}
    for start in SERIES:
        rows = []
        for seed in range(start, start+10):
            rng = np.random.default_rng(seed+720000)
            faults = [rng.choice(32, size=n, replace=False).tolist() for n in SIZES]
            rows.append(evaluate(seed, inputs, faults))
        results[str(start)] = summarize(rows, 80)
        print(start, results[str(start)]['counts'], flush=True)
    results['prior_failures'] = summarize([evaluate(seed, inputs, faults)
                                           for seed, faults in known_failures()], 27)
    print('CJ', results['prior_failures']['counts'], flush=True)
    return dict(kernel_sha256=lab.EXAMPLE, packet_sha256=cj.PACKET, results=results)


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


if __name__ == '__main__':
    main()
