"""Reconstruct the ledger without SQLite, project imports or the executed transaction code."""
from collections import Counter
import json
from pathlib import Path
from random import Random
import runpy

ROOT = Path(__file__).resolve().parents[1]
gv = runpy.run_path(str(Path(__file__).with_name('verify_gv.py')))
gi = runpy.run_path(str(ROOT/'social11gf/verify_gi.py'))
gr = gv['gr']
gf = gv['gf']
wire, digest, stamp = gv['wire'], gv['digest'], gi['tip']
PIN = '4d24ebcffa7e0e8602ec155d47401d10d0d4649f5a2a960c14fbd24f6bcf2c44'


def counts(n):
    flags = (0, 1)
    signs = (-1, 0, 1)
    return [[n[b, (x, y), z] for b in flags for x in signs for y in signs for z in flags],
            [n[b, a, z, v] for b in flags for a in (1, 2) for z in flags for v in signs],
            [n[b, a, z, 'all'] for b in flags for a in (1, 2) for z in flags],
            [n['u', 0], n['u', 1], n['n', 0], n['n', 1]],
            [n['all'], n['visible']]]


def draw(seed, t):
    rng = Random(f'gx-sample-{seed}-{t}')
    groups = [int(i >= 6 or t == 8) for i in range(12)]
    rng.shuffle(groups)
    cards, replies, actual = [], [], []
    for i, g in enumerate(groups):
        truth, high = rng.random() < .84, rng.randrange(2) == 1
        uses = rng.randrange(7)+(6 if high else 0)
        known = rng.randrange(8)
        key = f'gx-{seed}-{t}-{g}-{i}'
        c, r, *_ = gf['draw'](key, truth, high, 4 <= t < 9)
        supplier = Random('gv-third-'+key)
        missing = supplier.random() < .10
        flipped = supplier.random() < .04
        r[1] = 0 if missing else 1 if truth != flipped else -1
        cards.append(c)
        replies.append(r)
        actual.append([truth if known else None, uses])
    return groups, cards, replies, actual


def reconstruct(seed, bases, policies, prior, blank):
    if (len(bases) != 2 or bases[0]['case'][:2] == bases[1]['case'][:2]
            or bases[0]['parent'] != bases[1]['parent'] or any(b['events'] for b in bases)):
        raise ValueError('invalid GI scopes')
    scope = json.loads(wire(bases))
    root = authority = stamp(['gi-1', list(map(stamp, scope)), policies])
    current = stamp(['gx-1', authority, counts(prior)])
    owner, edition = ['first', 'first'], [0, 0]

    def token(k):
        return stamp([root, k, owner[k], edition[k], stamp(scope[k]), 0, policies[0]])

    def fresh():
        return gr['Memory'](blank, 'separate')

    members = {0: fresh(), 1: fresh()}
    steps, paid = Counter(), Counter()
    log, denied, controls, backlog = [], [], [], []
    charged = learned = lost = 0

    def snapshot(turn):
        pending = [[j, receipts] for j, receipts, *_ in backlog]
        records = []
        for k in sorted(members):
            agent = members[k]
            keys = [key for _, rows in pending for g, key, tag, n in rows if g == k and tag == token(k)]
            losses = [[v for mode in row for v in mode] for row in agent.losses[-4:]]
            records.append([k, token(k), steps[k], paid[k], counts(agent.total),
                            list(map(counts, agent.completed[-4:])), losses, keys])
        return [current, authority, turn, charged, learned, lost, stamp([records, pending])]

    def refuse(label, kind, data):
        denied.append([len(log), label, stamp([current, kind, data])])

    for t in range(14):
        if t in (4, 8, 9):
            action = 'revoke' if t == 8 else 'transfer'
            target = 'first' if t == 9 else 'second'
            entry = [action, 0, token(0), t+11, target, 'change'+str(t), None]
            authority = stamp([authority, entry])
            current = stamp([current, 'authority', entry])
            owner[0] = None if t == 8 else target
            edition[0] += 1
            scope[0]['closed'] = 11+t
            steps[0] = paid[0] = 0
            if t == 8:
                del members[0]
            else:
                members[0] = fresh()
            log.append(['authority', entry, snapshot(t)])
        if t >= 2:
            ordered, receipts, reports, args = backlog.pop(0)
            rows, expired = [], 0
            for k, key, tag, observed in reports:
                if tag == token(k):
                    members[k].close(*args[k])
                    rows.append([k, key, tag, observed])
                else:
                    expired += len(observed)
                    rows.append([k, key, tag, None])
            if expired:
                refuse({8: 'revoked', 9: 'returned'}.get(t, 'transferred'), 'settle', [ordered, reports])
            learned += 12-expired
            lost += expired
            current = stamp([current, 'settle', [ordered, rows]])
            log.append(['settle', [12-expired, expired], snapshot(t)])
            if t == 2:
                refuse('duplicate-feedback', 'settle', [ordered, rows])

        labels, cards, possible, actual = draw(seed, t)
        models = {k: m.current()[0] for k, m in members.items()}
        plan, pos, s = gv['options'](labels, cards, paid, models, 'balanced', '')
        alternative, reserved, _ = gv['options'](labels, cards, paid, {k: blank for k in members},
                                                 'balanced', '')
        if reserved != pos:
            raise ValueError('control changes bookings')
        controls.append(sum(a != b for a, b in zip(plan, alternative)))
        replies = [r[a] for r, a in zip(possible, plan)]
        flags = [[x[0][0], x[a][r]] for x, a, r in zip(s, plan, replies)]
        fee = sum(c[2+a] for c, a in zip(cards, plan) if a)
        if fee > 6:
            raise ValueError('order exceeds balance')
        data = [t, [[k, token(k)] for k in sorted(members)], labels, cards, plan, pos, replies]
        child = stamp([current, 'order', data])
        if t == 5:
            if len(backlog) != 1 or fee == 0:
                raise ValueError('absent crash probe')
            interrupted = [len(log), child, snapshot(t)]
        receipts, reports, args = [], [], {}
        for k in sorted(members):
            selection = [i for i, label in enumerate(labels) if label == k]
            quotes = [(cards[i], plan[i], replies[i]) for i in selection]
            observed = [actual[i] for i in selection]
            chosen = members[k].current()[1]
            candidates = members[k].candidates()
            quantities = [[gr['predicted'](m, *r) for m in candidates] for r in quotes]
            key = stamp(['gr-1', token(k), 'separate', steps[k], current, quotes, quantities, chosen])
            receipts.append([k, key, token(k), len(selection)])
            reports.append([k, key, token(k), observed])
            args[k] = (chosen, candidates, [(*r, *o) for r, o in zip(quotes, observed)])
            steps[k] += 1
            paid[k] += sum(a == 1 for _, a, _ in quotes)
        backlog.append([t, receipts, reports, args])
        current = child
        charged += fee
        log.append(['order', [plan, pos, replies, flags, fee, receipts], snapshot(t+1)])
        if t == 0:
            refuse('early', 'settle', [t, reports])
        if t == 5:
            denied.append([len(log), 'stale-order', current])
            refuse('duplicate-order', 'order', data)
    if (len(log), learned, lost, len(backlog)) != (29, 120, 24, 2):
        raise ValueError('incomplete settlement')
    return dict(seed=seed, bases=bases, log=log, denied=denied, interruption=interrupted, changed=controls)


def verify():
    raw = Path(__file__).with_name('ledger11gx.json').read_bytes()
    source = (ROOT/'social11gf/advice11gf.json').read_bytes()
    prior, blank = gr['initial'](), gv['neutral']()
    samples = json.loads(source)['training']
    rules = [gi['fit'](samples[:32]), gi['fit'](samples)]
    rows = [reconstruct(seed, r['bases'], rules, prior, blank)
            for seed, r in zip(range(1288, 1292), json.loads(raw)['series'], strict=True)]
    result = dict(schema='vw-gx-1', published=0, policy=rules, source=digest(source),
                  series=rows, passed=all(sum(r['changed']) > 0 for r in rows))
    if digest(raw) != PIN or wire(result)+b'\n' != raw:
        raise ValueError('inconsistent GX evidence')
    print('GX matched 116 transactions, 56 choices, delayed permissions, 32 rejected commands and fees')


if __name__ == '__main__':
    verify()
