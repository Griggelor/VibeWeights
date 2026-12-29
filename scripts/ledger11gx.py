"""Recover a real SQLite receiver after interrupting an unpaid publication."""
from dataclasses import astuple
import json
import os
from pathlib import Path
from random import Random
import subprocess
import sys
from tempfile import TemporaryDirectory

if __name__ == '__main__' and sys.argv[1:]:
    sys.path[:0] = [str(Path(__file__).resolve().parents[1]/'src'), str(Path(__file__).resolve().parent)]
from vibeweights.advice11gf import Model
from vibeweights.assess11fa import encode, pin
from vibeweights.groups11gv import Cohort, cells
from vibeweights.journal11gi import Entry, Journal
from vibeweights.ledger11gx import Ledger
if __package__:
    from . import journal11gi as gi
    from . import groups11gv as gv
else:
    import journal11gi as gi
    import groups11gv as gv

gf = gi.gf
SEEDS = range(1288, 1292)


def batch(seed, t, first_active):
    rng = Random(f'gx-sample-{seed}-{t}')
    groups = [0]*6+[1]*6 if first_active else [1]*12
    rng.shuffle(groups)
    cards, suppliers, feedback = [], [], []
    for i, k in enumerate(groups):
        key = f'gx-{seed}-{t}-{k}-{i}'
        truth, high = rng.random() < .84, bool(rng.randrange(2))
        uses = rng.randrange(7)+6*high
        observed = rng.randrange(8) != 0
        c, own, _ = gf.scene(key, truth, high, 4 <= t < 9)
        cards.append(c)
        suppliers.append(gv.source(key, truth, False, own))
        feedback.append((truth if observed else None, uses))
    return tuple(groups), tuple(cards), suppliers, feedback


def inputs(folder, journal=Journal):
    parent, host = gi.inputs(folder, journal)
    return parent, Ledger(host, Model.fit(gf.calibration()))


def child(folder, crash):
    if not crash:
        return inputs(folder)[1].read().snapshot()

    class Interrupted(Journal):
        def connect(self):
            db = super().connect()
            db.create_function('crash', 0, lambda: os._exit(73))
            db.execute('CREATE TEMP TRIGGER fail AFTER UPDATE ON receipt BEGIN SELECT crash(); END')
            return db
    inputs(folder, Interrupted)[1].publish((folder/'pending').read_bytes())
    raise ArithmeticError('failed to interrupt')


def restart(folder, raw, expected):
    (folder/'pending').write_bytes(raw)
    for mode in ('--crash', '--open'):
        result = subprocess.run([sys.executable, '-I', '-B', '-W', 'error',
                                 str(Path(__file__).resolve()), mode, str(folder)],
                                cwd=folder, capture_output=True, timeout=30)
        if mode == '--crash':
            if result.returncode != 73:
                raise ArithmeticError('unexpected process exit')
        elif result.returncode or result.stdout != encode(expected)+b'\n':
            raise ArithmeticError('recovery diverged')


def exercise(seed, folder):
    original, world, _ = gi.fg.fa.history('stable', seed)
    cases = gi.fg.notices(seed, 'routine', original, world)[:2]
    packed = original.pack()
    (folder/'parent').write_bytes(packed)
    (folder/'input').write_bytes(encode(dict(pin=pin(packed), cases=list(map(astuple, cases)))))
    host, db = inputs(folder)
    reference = db.new()
    if db.create().snapshot() != reference.snapshot():
        raise ArithmeticError('incompatible starting states')
    bases = [json.loads(t.pack()) for _, _, t in reference.gi.slots]
    log, denied, queued, comparisons = [], [], [], []

    def commit(raw):
        expected = reference.apply(raw)
        actual = db.publish(raw)
        if actual != expected or db.host.read() != reference.gi:
            raise ArithmeticError('changed state, decision or jurisdiction')
        log.append(expected)
        return actual[1]

    def reject(name, raw):
        before = reference.snapshot()
        try:
            db.publish(raw)
        except ValueError:
            if db.read().snapshot() != before:
                raise ArithmeticError('invalid command changed published state')
            denied.append([len(log), name, pin(raw)])
            return
        raise ArithmeticError('invalid command accepted')

    transition = {4: ('transfer', 'second'), 8: ('revoke', 'second'), 9: ('transfer', 'first')}
    for t in range(14):
        if t in transition:
            kind, owner = transition[t]
            event = Entry(kind, 0, reference.gi.token(0), 11+t, owner, 'change'+str(t))
            commit(reference.command('authority', astuple(event)))
        if t >= 2:
            ordered, reports = queued[t-2]
            current = []
            for k, key, token, observed in reports:
                valid = token == reference.gi.token(k)
                current.append([k, key, token, observed if valid else None])
            if current != reports:
                reject('revoked' if t == 8 else 'returned' if t == 9 else 'transferred',
                       reference.command('settle', [ordered, reports]))
            cmd = reference.command('settle', [ordered, current])
            commit(cmd)
            if t == 2:
                reject('duplicate-feedback', reference.command('settle', [ordered, current]))

        state = db.read()
        labels, cards, suppliers, feedback = batch(seed, t, state.gi.slots[0][0] is not None)
        plan, reserved = state.plan(labels, cards)
        if (plan, reserved) != reference.plan(labels, cards):
            raise ArithmeticError('divergent demand')
        # A fresh comparison uses the same prior, active set and booked probes, without learning.
        cold = Cohort(db.prior, groups=tuple(sorted(state.groups.agents)))
        cold.booked.update(state.groups.booked)
        untouched, control = cold.plan(labels, cards)
        if control != reserved:
            raise ArithmeticError('unequal probe histories')
        comparisons.append(sum(x != y for x, y in zip(plan, untouched, strict=True)))
        replies = gf.execute(cards, suppliers, plan, limit=6)
        cmd = state.order(labels, cards, replies)
        if t == 5:
            interrupted = [len(log), pin(cmd), state.snapshot()]
            if not state.pending or not any(plan):
                raise ArithmeticError('missing outstanding or new charge')
            restart(folder, cmd, state.snapshot())
            host, db = inputs(folder)
        _, _, _, _, _, due = commit(cmd)
        rows = [[k, key, token, [feedback[i] for i in cells(labels, k)]] for k, key, token, _ in due]
        queued.append((t, rows))
        if t == 0:
            reject('early', reference.command('settle', [t, rows]))
        if t == 5:
            reject('stale-order', cmd)
            reject('duplicate-order', reference.command('order', json.loads(cmd)[2]))
    if (len(reference.pending) != 2 or db.read().snapshot() != reference.snapshot()
            or host.pack() != packed or original.pack() != packed):
        raise ArithmeticError('unexpected final state')
    return dict(seed=seed, bases=bases, log=log, denied=denied, interruption=interrupted,
                changed=comparisons)


def run(seeds=SEEDS):
    result = []
    for s in gf.starts(seeds, SEEDS):
        with TemporaryDirectory() as work:
            result.append(exercise(s, Path(work)))
    return dict(schema='vw-gx-1', published=0, policy=list(map(astuple, gi.policies())),
                source=gf.GF_PIN, series=result, passed=all(sum(r['changed']) > 0 for r in result))


if __name__ == '__main__':
    if len(sys.argv) == 1:
        result = run()
    elif len(sys.argv) == 3 and sys.argv[1] in ('--open', '--crash'):
        result = child(Path(sys.argv[2]), sys.argv[1] == '--crash')
    else:
        raise SystemExit('usage: ledger11gx.py')
    print(encode(result).decode())
