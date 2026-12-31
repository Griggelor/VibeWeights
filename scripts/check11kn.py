"""Recalculate KN from the Banking77 originals without importing any KN/KF/JY/JV code."""
from base64 import b64encode
from hashlib import sha256
from pathlib import Path
from random import Random
import json
import struct
import sys

import numpy as np

if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from banking11js import corpus, FILES


def digest(blob):
    return sha256(blob).hexdigest()


def wire(obj):
    return json.dumps(obj, sort_keys=True, separators=(',', ':'), allow_nan=False).encode('ascii')


def packet(rows):
    return struct.pack('<4sII', b'JO01', *rows.shape) + rows.astype('<i4').tobytes()


def metadata(rows):
    raw = packet(np.stack(sorted(rows, key=lambda x: x.astype('<i4').tobytes())))
    data = dict(format='jv-source-v1', features='jo-ascii-word4-trigram1-crc32-2048-l2-1024-v1',
                data=b64encode(raw).decode('ascii'))
    content = wire(dict(data, sha256=digest(wire(data))))+b'\n'
    return dict(key=digest(content), size=len(content))


def norm(v):
    return np.rint(v*32768./np.sqrt(v.astype(float) @ v.astype(float))).astype(np.int64)


def fit(groups):
    x = np.concatenate(groups).astype(float)
    classes = np.repeat(np.arange(len(groups)), list(map(len, groups)))
    target = np.equal.outer(np.arange(len(groups)), classes).astype(float)
    gram = x @ x.T
    penalty = np.trace(gram)/len(x)
    gram[np.diag_indices(len(x))] += penalty
    weights = np.linalg.solve(gram.T, target.T).T @ x
    return np.stack([norm(np.rint(v*1e9).astype(np.int64)) for v in weights])


def strict(own, bank, threshold=0):
    """Literal best partner in both directions. Each proposal is a physical vector."""
    selected = {}
    for i, left in enumerate(own):
        if not len(bank):
            continue
        scores = [int(left @ right) for right in bank]
        top = max(scores)
        if top <= threshold or scores.count(top) != 1:
            continue
        right = bank[scores.index(top)]
        if all(int(other @ right) < top for j, other in enumerate(own) if i != j):
            selected[i] = digest(right.astype('<i4').tobytes())
    return selected


def limit(a, b):
    # Enumerate prior and impostor scores including both directions, prefer the larger cut.
    matrix = a @ b.T
    same, other = [], []
    for row in (matrix, matrix.T):
        for i, values in enumerate(row.tolist()):
            same.append(values.pop(i))
            other.append(max(values))
    candidates = same + other
    return max(0, max(set(candidates + [min(candidates)-1]),
                      key=lambda t: (sum(v > t for v in same)+sum(v <= t for v in other), t)))


def combine(own, rows, links):
    head = own.copy()
    for i in range(len(own)):
        adds = [q*rows[key] for target, key, q in links if target == i and q]
        if adds:
            head[i] = norm(4*own[i]+sum(adds))
    return head


def proposals(own, subsets, packets):
    origins, rows = {}, {}
    for line, bank in packets.items():
        for row in bank:
            key = digest(row.astype('<i4').tobytes())
            origins.setdefault(key, []).append(line)
            rows[key] = row

    def assign(left):
        available = [r for r in rows.values() if not (left == r).all(axis=1).any()
                     and not (own == r).all(axis=1).any()]
        return strict(left, available), len(rows)-len(available)

    matches, copies = assign(own)
    choices = []
    folds = [(model, x, y, assign(model)[0]) for model, x, y in subsets]
    for i, key in matches.items():
        effects = [[0, 0] for _ in range(5)]
        count = 0
        for model, x, y, selected in folds:
            if selected.get(i) != key:
                continue
            count += 1
            base = (x @ model.T).argmax(axis=1) == y
            for pair, level in zip(effects, [0, 1, 2, 4, 8], strict=True):
                changed = model.copy()
                if level:
                    changed[i] = norm(4*model[i]+level*rows[key])
                after = (x @ changed.T).argmax(axis=1) == y
                pair[0] += int(np.count_nonzero(after & ~base))
                pair[1] += int(np.count_nonzero(base & ~after))
        value = [good-bad for good, bad in effects]
        choice = [0, 1, 2, 4, 8][value.index(max(value))]
        choices.append(dict(target=i, row=key, owners=sorted(set(origins[key])), folds=count,
                            effects=effects, quarters=choice))
    return dict(distinct=len(rows), copies=sum(map(len, packets.values()))-len(rows),
                self_copies=copies, proposals=choices), rows


def school(seed, train, test):
    layouts = dict(partial=([0, 7], [1, 2, 3, 6, 9, 10, 20, 27, 69]),
                   foreign=([7, 11], [6, 9, 10, 20, 27, 31, 45, 64, 69]))
    labels = sorted(set(range(5)).union(*(set(g) for pair in layouts.values() for g in pair)))
    ids = {i: Random('kf-%d-%d' % (seed, i)).sample(range(len(train[i])), 30) for i in labels}
    groups = [np.stack(sorted(train[i][ids[i][:6+i]], key=lambda x: x.astype('<i2').tobytes()))
              for i in range(5)]
    own = fit(groups)
    exam = np.concatenate([g[:16] for g in test[:5]])
    gold = np.arange(80)//16
    local = (exam @ own.T).argmax(axis=1) == gold
    halves = [np.stack([norm(group[t::2].sum(axis=0)) for group in groups]) for t in (0, 1)]
    diagnostics = [fit([group[t::2] for group in groups]) for t in (0, 1)]
    folds = []
    for t in range(3):
        model = fit([np.delete(g, np.arange(t, len(g), 3), axis=0) for g in groups])
        held = [group[t::3] for group in groups]
        folds.append((model, np.concatenate(held), np.repeat(np.arange(5), list(map(len, held)))))

    def evaluate(head, selected, truth):
        answers = (exam @ head.T).argmax(axis=1)
        good = answers == gold
        return dict(answers=''.join(map(str, answers)), head=digest(packet(head)),
                    used=len(selected), right=sum(i == truth[key] for i, key, _ in selected),
                    hits=int(good.sum()), fixed=int(np.count_nonzero(good & ~local)),
                    lost=int(np.count_nonzero(~good & local)))

    cases = {}
    for case, (a, b) in layouts.items():
        x = fit([train[k][ids[k][10:18+k % 3]] for k in a])
        y = fit([train[k][ids[k][20:28+k % 3]] for k in b])
        z = fit([train[k][[i for i in range(len(train[k])) if i not in ids[k]][:8+k % 3]] for k in a])
        truth = {digest(row.astype('<i4').tobytes()): k for k, row in
                 zip(a+b+a, np.concatenate([x, y, z]), strict=True)}
        packets = dict(A=x, B=y, C1=np.stack([x[0], y[0]]), C2=np.stack([x[0], z[0]]), C3=z)
        active, states = {}, []
        for op in ('A', 'B', 'C1', 'C2', '-A', 'C3', '-B', '-C'):
            if op[0] == '-':
                del active[op[1]]
            else:
                active[op[0]] = packets[op]
            report, rows = proposals(own, folds, active)
            links = [(p['target'], p['row'], p['quarters']) for p in report['proposals'] if p['quarters']]
            item = dict(step=op, audit=report, direct=evaluate(combine(own, rows, links), links, truth))
            if op == 'B':
                controls = {}
                for key, q in [('quarter', 1), ('half', 2), ('union', 4)]:
                    links = [(p['target'], p['row'], q) for p in report['proposals']]
                    controls[key] = evaluate(combine(own, rows, links), links, truth)
                for key, cutoff in [('mutual', 0), ('guarded', limit(*halves)),
                                    ('regression', limit(*diagnostics))]:
                    links = []
                    for source in [x, y]:
                        matches = strict(own, source, cutoff)
                        if key != 'mutual':
                            for left in halves:
                                part = strict(left, source, 0 if key == 'regression' else cutoff)
                                matches = {i: h for i, h in matches.items() if part.get(i) == h}
                        links.extend((i, h, 4) for i, h in matches.items())
                    controls[key] = evaluate(combine(own, rows, links), links, truth)
                item['controls'] = controls
            states.append(item)
        cases[case] = dict(packets={name: metadata(bank) for name, bank in packets.items()}, states=states)
    return dict(seed=seed, split=digest(wire(ids)), cases=cases, local=evaluate(own, [], {}))


def verify(folder, report):
    train, test = corpus(folder)
    expected = dict(schema='vw-banking-kn-1', files=FILES,
                    schools=[school(i, train, test) for i in range(82000, 82004)])
    if wire(expected)+b'\n' != Path(report).read_bytes():
        raise ValueError('KN report differs from the original-data reconstruction')
    return expected


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('usage: check11kn.py BANKING_DIRECTORY REPORT')
    verify(*sys.argv[1:])
    print('KN OK: 64 states, 5120 deployed predictions, 48 comparison heads, 4 local models')
