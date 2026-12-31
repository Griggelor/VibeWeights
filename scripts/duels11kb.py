"""PT11KB. Replay the exact paid JR prefixes at several local candidate widths."""
from argparse import ArgumentParser
from itertools import permutations
import json
from pathlib import Path
from random import Random
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np

import experts11jg as base
from experts11jg import digest
from vibeweights import experts11jg as jg, portable11jg as wire
from vibeweights import purchase11jr as jr, duels11kb as kb, compact11jn as compact

FIRST = dict(uci=28000, fashion=28008, kmnist=28016)
EARLY = (20, 14, 23)


def panel(source):
    name, x, y, images, labels = source
    ids = sorted(i for k in range(10) for i in np.flatnonzero(labels == k)[800:900])
    if len(ids) != 1000:
        raise ValueError('incomplete KB panel')
    return name, *(a.astype('i8') for a in (x, y, images[ids], labels[ids]))


def isolated(packets, exam):
    unique = dict.fromkeys(packets)
    with TemporaryDirectory() as root:
        path = Path(root)
        for module in (wire, compact, kb):
            shutil.copyfile(module.__file__, path/Path(module.__file__).name)
        np.save(path/'exam.npy', exam, allow_pickle=False)
        frames = b''.join(len(data).to_bytes(4, 'little') + data for data in unique)
        raw = subprocess.check_output(
            [sys.executable, '-I', '-B', '-W', 'error', 'duels11kb.py', str(len(unique))],
            cwd=root, input=frames, timeout=90)
    offset = 0
    for head in unique:
        trace = kb.apply(head, exam)
        if trace.tobytes() != raw[offset:offset+trace.size]:
            raise ArithmeticError('isolated classifier differs')
        if head[:4] == b'JG1D':
            baseline = wire.apply(head, exam)
            if not np.array_equal(trace[:, [0, 1, 5, 4]], baseline[:, [0, 1, 2, 4]]):
                raise ArithmeticError('JR route changed')
        unique[head] = trace
        offset += trace.size
    if offset != len(raw):
        raise ArithmeticError('unexpected frame count')
    return unique


def checkout(own, later, duties, donors, policy):
    """Retain the actual paid offers, including batch boundaries, for later withdrawal."""
    paid, committed = [], []

    def supplier(query):
        offers = tuple(jg.teach(query, group) for group in donors)
        paid.append(jg.Receiver(query, offers))
        return offers

    def feedback(answers):
        if len(answers) != len(later[0]) or committed:
            raise ValueError('incomplete or repeated feedback')
        committed.append(digest(answers))
        return later[1]

    packet, steps = jr.purchase(own, duties, later[0], feedback, supplier, policy)
    d, bought, _ = kb.unpack(packet)
    total = sum(row['bytes'] for row in steps)
    if (len(steps) != len(paid) or total != 160*len(steps)+(12+8*(d+1))*len(bought)
            or len(committed) != 1 or bought != duties[:len(bought)]):
        raise ArithmeticError('unbalanced ledger')
    record = dict(steps=steps, first=committed[0], count=len(bought), cost=total,
                  uses=len(bought)*96)
    return packet, paid, record


def withdraw(paid, revised):
    """Rebuild from retained batches and independently from the surviving offers."""
    if not paid or any(len(receiver.offers) != 2 for receiver in paid):
        raise ValueError("two retained slots required for every purchase")
    d = revised.shape[1]-1
    tasks, rows, expected = [], [], []
    own = wire.encode(b'JG1D', d, (), revised)
    for received in paid:
        survivor = received.without(0)
        _, duties, bank = kb.unpack(survivor.fuse(revised)[0])
        tasks.extend(duties)
        rows.extend(bank[10:])
        expected.extend(wire.decode(received.offers[1], b'JG1A')[2])
        empty = survivor.without(0).fuse(revised)[0]
        if empty != own:
            raise ArithmeticError('residual specialist')
    single = wire.encode(b'JG1D', d, tuple(tasks), np.vstack((revised, rows)))
    if single != wire.encode(b'JG1D', d, tuple(tasks), np.vstack((revised, expected))):
        raise ArithmeticError('single withdrawal drift')
    return single, empty


def assess(trace, truth, width=None):
    """Apply the same local reference to contests and the full vote."""
    first, second = trace[:, :2].T
    pred, used = trace[:, 2*width:2*width+2].T if width else (trace[:, 10], None)
    good, local, two = pred == truth, first == truth, trace[:, 4] == truth
    return dict(hit=int(good.sum()), gain=int((good & ~local).sum()),
                loss=int((local & ~good).sum()), beyond=int((good & ~local & (second != truth)).sum()),
                plus=int((good & ~two).sum()), minus=int((two & ~good).sum()),
                used=int(used.sum()) if width else len(truth)*45,
                prediction=digest(pred.tobytes()))


def measure(head, trace, truth):
    return dict(bytes=len(head), dots=len(truth)*(10+len(kb.unpack(head)[1])),
                head=digest(head), trace=digest(trace.tobytes()),
                **{str(k): assess(trace, truth, k) for k in (2, 3, 4)})


def scenario(seed, block, n):
    def part(lo, hi):
        return block[:, lo:hi].reshape(-1, block.shape[2]), np.repeat(np.arange(10), hi-lo)

    split = 57+n
    early, confusion = jg.observe(part(54, 57), part(57, split))
    duties = jr.rankings(seed, confusion)['ranked']
    own = jg.local(*part(54, split))
    later = part(split, 83)
    donors = block[:, :24], block[:, 24:48]
    record = dict(early=digest(early.tobytes()), order=duties, arms={})
    orders = {}
    for key, rule, size in [('jr', 'adaptive', 45), ('ten', 'once', 10), ('full', 'once', 45)]:
        bought, paid, cost = checkout(own, later, duties[:size], donors, rule)
        orders[key] = bought, paid
        record['arms'][key] = cost
    revised = jg.local(*part(54, 83))
    heads = {}
    for key, (bought, paid) in orders.items():
        single, empty = withdraw(paid, revised)
        heads[key] = dict(before=bought, after=jr.replace_local(bought, revised),
                          single=single, none=empty)
    # Counterfactuals are formed only after the actual purchases have ended.
    d, tasks, bank = kb.unpack(heads['full']['after'])
    curve = {size: wire.encode(b'JG1D', d, tasks[:size], bank[:10+size]) for size in jr.SIZES}
    for key in heads:
        if curve[record['arms'][key]['count']] != heads[key]['after']:
            raise ArithmeticError('different paid weights at same budget')
    pairs = kb.all_pairs(heads['full']['after'])
    votes = dict(raw=compact.pack(pairs), reduced=compact.pack(compact.reduce_votes(pairs)))
    return record, heads, curve, votes


def school(seed, x, y, exam, truth):
    indices = [Random(f'kb-{seed}-{k}').sample(np.flatnonzero(y == k).tolist(), 83)
               for k in range(10)]
    block = x[indices]
    if len(set(map(bytes, np.vstack((block.reshape(830, -1), exam))))) != 830+len(exam):
        raise ValueError('duplicate split')
    trials = {str(n*10): scenario(seed, block, n) for n in EARLY}
    packets = []
    for _, heads, curve, votes in trials.values():
        for group in (*heads.values(), curve, votes):
            packets.extend(group.values())
    routes = isolated(packets, exam)
    results = {}
    for key, (record, heads, curve, votes) in trials.items():
        results[key] = record
        for arm, states in heads.items():
            for step, head in states.items():
                record['arms'][arm][step] = measure(head, routes[head], truth)
        record['curve'] = {str(n): [int((routes[h][:, j] == truth).sum()) for j in (4, 6)]
                           for n, h in curve.items()}
        record['jn'] = {}
        for label, h in votes.items():
            ballot = routes[h]
            for state in ('before', 'after'):
                trace = routes[heads['full'][state]]
                if (not np.array_equal(trace[:, 10:], ballot[:, 1:])
                        or not np.array_equal(ballot, routes[votes['raw']])):
                    raise ArithmeticError('changed full vote')
                record['jn'][state] = assess(np.column_stack((trace[:, :10], ballot[:, 0])), truth)
            record['jn'][label] = dict(head=digest(h), bytes=len(h), dots=45*len(exam),
                                       trace=digest(ballot.tobytes()))
    return dict(seed=seed, splits=results)


def redistribute(schools, cut):
    rows = [s['splits'][cut] for s in schools]
    sizes = [r['arms']['jr']['count'] for r in rows]
    outcomes = set(permutations(sizes))
    report = {}
    for i, width in enumerate(('2', '3')):
        actual = sum(r['arms']['jr']['after'][width]['hit'] for r in rows)
        scores = [sum(r['curve'][str(n)][i] for r, n in zip(rows, order, strict=True))
                  for order in outcomes]
        report[width] = dict(actual=actual, count=len(scores), total=sum(scores),
                             at_least=sum(s >= actual for s in scores))
    return report


def run(folder=None):
    if folder is None:
        name, data = 'uci', base.load(None)
    else:
        import panels11ji
        name, *data = panel(panels11ji.inputs(folder))
    start = FIRST[name]
    schools = [school(seed, *data) for seed in range(start, start+8)]
    return dict(name=name, version=1, size=len(data[-1]), schools=schools,
                panel=digest(data[2].astype('u1').tobytes()+data[3].astype('u1').tobytes()),
                allocation={cut: redistribute(schools, cut) for cut in schools[0]['splits']})


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path, nargs='?')
    print(json.dumps(run(parser.parse_args().folder), sort_keys=True, separators=(',', ':')))
