"""PT11CB. Only this laboratory knows oracle labels and constructs lesson sets."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
from time import perf_counter, process_time_ns

import numpy as np

from vibeweights.chain11cb import OBJECTS, Network, Table, apply, packet, run, train

SEEDS = (32800, 82800)
LENGTHS = (2, 3, 5, 8, 13, 21)
ARMS = ('founder', 'transfer', 'local', 'table', 'swapped', 'reverse')
GROUPS = ('P', 'A', 'B')
OPERATIONS = np.array([[1, 2, 3, 0], [1, 0, 2, 3]])


def world(seed):
    rng = np.random.default_rng(seed)
    groups = dict(zip(GROUPS, np.split(rng.permutation(OBJECTS), 3), strict=True))
    facts = np.empty(OBJECTS, int)
    for ids in groups.values():
        facts[ids] = rng.permutation(np.arange(16) % 4)
    new = facts.copy()
    new[groups['A']] = (facts[groups['A']] + rng.integers(1, 4)) % 4
    return groups, facts, new


def lessons(ids, facts, *, generic=False):
    items = np.repeat(ids, 10)
    given = np.tile(np.repeat(np.arange(-1, 4), 2), len(ids))
    ops = np.tile([0, 1], 5*len(ids))
    if generic:
        items = np.r_[items, np.full(32, -1)]
        given = np.r_[given, np.tile(np.repeat(np.arange(4), 2), 4)]
        ops = np.r_[ops, np.tile([0, 1], 16)]
    labels = OPERATIONS[ops, np.where(given < 0, facts[items], given)]
    return items, given, ops, labels


def chains(seed):
    rng = np.random.default_rng(seed+300000)
    for length in LENGTHS:
        count = min(20, 2**length-2)
        numbers = rng.choice(2**length-2, size=count, replace=False) + 1
        moves = (numbers[:, None] >> np.arange(length)) & 1
        if length < 2 or not (moves.min(1) == 0).all() or not (moves.max(1) == 1).all():
            raise AssertionError('expected mixed, unseen chains')
        yield moves


def answer(start, commands):
    state = start.copy()
    for op in commands.T:
        state = OPERATIONS[op, state]
    return state


def exam(facts, commands):
    ids = np.repeat(np.arange(OBJECTS), 4*len(commands))
    offset = np.tile(np.repeat(np.arange(4), len(commands)), OBJECTS)
    given = np.where(offset == 0, -1, (facts[ids]+offset) % 4)
    moves = np.tile(commands, (4*OBJECTS, 1))
    start = np.where(given < 0, facts[ids], given)
    return ids, given, moves, OPERATIONS[moves[:, 0], start], answer(start, moves), answer(start, moves[:, ::-1])


def timed(times, name, function, *args, **kwargs):
    start = process_time_ns()
    result = function(*args, **kwargs)
    times[name] = times.get(name, 0) + process_time_ns() - start
    return result


def line(seed):
    groups, old, facts = world(seed)
    p, a, b = (groups[k] for k in GROUPS)
    root = lessons(np.r_[p, a], old, generic=True)
    update, later = lessons(a, facts), lessons(b, facts)
    times = {}
    base = timed(times, 'founder', train, root, seed)
    left = timed(times, 'branches', train, update, seed+1, start=base, subset=a)
    right = timed(times, 'branches', train, later, seed+2, start=base, subset=b)
    first = timed(times, 'local', train, update, seed+1, start=base)
    local = timed(times, 'local', train, later, seed+2, start=first)
    table = timed(times, 'table', Table.from_lessons, root, update, later)
    start = process_time_ns()
    parts = (packet(base, left, a), packet(base, right, b))
    combined = apply(base, *parts)
    times['transfer'] = process_time_ns() - start
    swapped = apply(base, *((ids, np.roll(data, 1, axis=0)) for ids, data in parts))
    undone = apply(combined, (a, base[0][a]))
    if any(u.tobytes() != v.tobytes() for u, v in zip(undone, right, strict=True)):
        raise AssertionError('selective rollback changed the independent branch')
    readers = dict(founder=Network(base), transfer=Network(combined), local=Network(local),
                   table=table, swapped=Network(swapped), reverse=Network(combined))
    lengths = {}
    inferences = {}
    for commands in chains(seed):
        ids, given, ops, first_y, gold, inverse = exam(facts, commands)
        masks = {name+suffix: np.isin(ids, group) & mask
                 for name, group in groups.items()
                 for suffix, mask in (('_memory', given < 0), ('_given', given >= 0))}
        masks['order_sensitive'] = inverse != gold
        actual = {}
        for arm, reader in readers.items():
            task = ops[:, ::-1] if arm == 'reverse' else ops
            actual[arm] = timed(inferences, arm, run, reader, ids, given, task)
        for old_stage, new_stage in zip(actual['founder'], actual['transfer'], strict=True):
            protected = np.isin(ids, p)
            if not np.array_equal(old_stage[protected], new_stage[protected]):
                raise AssertionError('protected answers changed')
        recovered = run(Network(undone), ids, given, ops)
        expected = run(Network(right), ids, given, ops)
        if any(not np.array_equal(x, y) for x, y in zip(recovered, expected, strict=True)):
            raise AssertionError('rollback answers changed')
        counts = {name: int(mask.sum()) for name, mask in masks.items()}
        results = {arm: {name: [int(((first_pred == first_y) & mask).sum()),
                                int(((last == gold) & mask).sum())] for name, mask in masks.items()}
                   for arm, (first_pred, last) in actual.items()}
        lengths[str(commands.shape[1])] = dict(cases=counts, scores=results)
    return dict(seed=seed, lengths=lengths, cpu_ns=times, inference_ns=inferences,
                network_bytes=sum(x.nbytes for x in base), table_bytes=table.named.nbytes+table.explicit.nbytes,
                transferred_bytes=sum(x.nbytes+y.nbytes for x, y in parts),
                model=sha256(b''.join(p.tobytes() for p in combined)).hexdigest())


def summary(rows, start):
    if [r['seed'] for r in rows] != list(range(start, start+10)):
        raise ValueError('incomplete trial series')
    limits = {}
    totals = {name: {} for name in ARMS}
    by_length = {}
    for length in LENGTHS:
        blocks = [r['lengths'][str(length)] for r in rows]
        expected = min(20, 2**length-2)*16
        names = [name+suffix for name in GROUPS for suffix in ('_memory', '_given')]
        for b in blocks:
            if (any(b['cases'][k] != expected*(3 if k.endswith('_given') else 1) for k in names)
                    or not 0 <= b['cases']['order_sensitive'] <= 12*expected):
                raise ValueError('invalid trial counts')
        by_length[str(length)] = dict(cases=120*expected, **{
            a: sum(b['scores'][a][k][1] for b in blocks for k in names) for a in ARMS})
        for name in names+['order_sensitive']:
            limits[name] = limits.get(name, 0) + sum(b['cases'][name] for b in blocks)
            for a in ARMS:
                counts = totals[a].setdefault(name, [0, 0])
                for i in range(2):
                    counts[i] += sum(b['scores'][a][name][i] for b in blocks)
    main = totals['transfer']
    changed = ('A_memory', 'B_memory')
    criteria = dict(groups=all(20*main[k][1] >= 19*limits[k] for k in names),
                    lengths=all(20*g['transfer'] >= 19*g['cases'] for g in by_length.values()),
                    new_facts=all(2*sum(main[k][1]-totals[a][k][1] for k in changed) >=
                                  sum(limits[k] for k in changed) for a in ('founder', 'swapped')),
                    order=limits['order_sensitive'] > 0 and
                    5*(main['order_sensitive'][1]-totals['reverse']['order_sensitive'][1])
                    >= 4*limits['order_sensitive'])
    return dict(passed=all(criteria.values()), criteria=criteria, limits=limits, totals=totals,
                by_length=by_length, rows=rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    start = perf_counter()
    results = {}
    for base in SEEDS:
        report = summary([line(base+i) for i in range(10)], base)
        results[base] = report
        print(base, report['criteria'], flush=True)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open('x') as out:
        json.dump(dict(results=results, seconds=perf_counter()-start, python=sys.version.split()[0],
                       numpy=np.__version__), out, separators=(',', ':'), allow_nan=False)
        out.write('\n')
