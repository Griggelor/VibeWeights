"""Reissue reservations and test local failure both before and after the GX commit."""
from dataclasses import astuple
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

if __name__ == '__main__':
    sys.path[:0] = [str(Path(__file__).resolve().parents[1]/'src'), str(Path(__file__).resolve().parent)]
from vibeweights.assess11fa import encode, pin
from vibeweights.classroom11hs import HB_PIN, bind
from vibeweights.journal11gi import Entry, Journal
from vibeweights.lessons11ho import SchoolLedger
if __package__:
    from . import journal11gi as gi
else:
    import journal11gi as gi


def open_ledger(work, journal=Journal):
    _, host = gi.inputs(work, journal)
    rows = tuple(map(tuple, json.loads((work/'syllabus').read_bytes())))
    return SchoolLedger(host, rows)


def child(mode, work):
    class Interrupted(Journal):
        def connect(self):
            db = super().connect()
            db.create_function('stop_write', 0, lambda: os._exit(73))
            db.execute('CREATE TEMP TRIGGER fail AFTER UPDATE ON receipt BEGIN SELECT stop_write(); END')
            return db
    if mode == 'read':
        return open_ledger(work).read().snapshot()
    if mode not in ('before', 'after'):
        raise ValueError('unknown interruption')
    db = open_ledger(work, Interrupted if mode == 'before' else Journal)
    db.publish((work/'payment').read_bytes())
    if mode == 'after':
        os._exit(74)
    raise ArithmeticError('failed to interrupt transaction')


def interrupt(work, raw, before, after):
    (work/'payment').write_bytes(raw)
    for mode, code, target in (('before', 73, before), ('after', 74, after)):
        base = [sys.executable, '-I', '-B', '-W', 'error', str(Path(__file__).resolve())]
        for op, status in ((mode, code), ('read', 0)):
            p = subprocess.run([*base, op, str(work)], cwd=work, capture_output=True, timeout=30)
            if p.returncode != status or p.stderr or p.stdout != (b'' if status else encode(target)+b'\n'):
                raise ArithmeticError(f'unexpected {op} during {mode} interruption: {p.stderr!r}')


def prepare(work, seed, rows):
    parent, state, _ = gi.fg.fa.history('stable', seed)
    cases = gi.fg.notices(seed, 'routine', parent, state)[:2]
    packed = parent.pack()
    (work/'parent').write_bytes(packed)
    (work/'input').write_bytes(encode(dict(pin=pin(packed), cases=list(map(astuple, cases)))))
    (work/'syllabus').write_bytes(encode(rows))
    return open_ledger(work)


def exercise(seed, rows, work, handover):
    db = prepare(work, seed, rows)
    state = db.new()
    if db.create().snapshot() != state.snapshot():
        raise ArithmeticError('unexpected starting balance')
    bases = [json.loads(t.pack()) for _, _, t in state.gi.slots]
    log, denied = [], []
    interrupted = None

    def commit(raw, crash=False):
        nonlocal db, interrupted
        before = state.snapshot()
        expected = state.apply(raw)
        if crash:
            if not expected[1][-1] or expected[0] != 'pay' or not before[2]:
                raise ArithmeticError('missing outstanding or new payment')
            interrupted = [len(log), pin(raw), before, expected[2]]
            interrupt(work, raw, before, expected[2])
            db = open_ledger(work)
            reject('committed', raw)
        elif db.publish(raw) != expected:
            raise ArithmeticError('publication diverged')
        if db.read().snapshot() != state.snapshot() or db.host.read() != state.gi:
            raise ArithmeticError('readback diverged')
        log.append(expected)

    def reject(name, raw):
        try:
            db.publish(raw)
        except ValueError:
            if db.read().snapshot() != state.snapshot():
                raise ArithmeticError('rejection changed confirmed state')
            denied.append([len(log), name, pin(raw)])
            return
        raise ArithmeticError('invalid publication accepted')

    def transfer(kind, owner, clock):
        event = Entry(kind, 0, state.gi.token(0), clock, owner, f'lesson{clock}')
        commit(state.command('authority', astuple(event)))

    for i, (name, bought, fee, score, slot, item) in enumerate(rows):
        issued = state.reserve()
        commit(issued)
        if handover and i in (2, 4):
            old = state.held
            transfer('transfer', 'second', 20+i*3)
            if i == 2:
                transfer('revoke', 'second', 21+i*3)
                reject('revoked', state.command('reserve', old))
                transfer('transfer', 'first', 22+i*3)
            reject('retired', state.command('pay', old))
            commit(state.reserve())
        if i == 0:
            reject('premature', state.command('result', [name, item, state.gi.token(slot), score]))
            reject('old-revision', issued)
        other = next((r for r in rows if r[2] == fee and r[5] != item), None)
        if bought and other and not any(d[1] == 'same-price' for d in denied):
            forged = list(state.held)
            forged[1] = other[5]
            reject('same-price', state.command('pay', forged))
        payment = state.pay()
        commit(payment, crash=i >= 2 and bought and interrupted is None)
        if i == 0:
            reject('duplicate', state.command('pay', json.loads(payment)[2]))
        if i >= 2:
            raw = state.settle()
            data = json.loads(raw)[2]
            if data[3] is None or i == 2:
                data[3] = rows[i-2][3] if data[3] is None else (data[3]+1)%41
                reject('wrong-result', state.command('result', data))
            commit(raw)
    while state.due:
        commit(state.settle())
    if (interrupted is None or not any(d[1] == 'same-price' for d in denied)
            or state.spent != sum(r[2] for r in rows)
            or state.scored+state.expired != len(rows)
            or not handover and (state.expired or sum(state.credits) != sum(r[3] for r in rows))):
        raise ArithmeticError('incomplete or inconsistent lesson replay')
    return dict(seed=seed, bases=bases, log=log, denied=denied, interruption=interrupted)


def local():
    return tuple((f'lesson-{i}', price > 0, price, 3+i, i%2, f'activity-{i}')
                 for i, price in enumerate((2, 0, 1, 2, 1, 0, 2, 1)))


def replay_hb(raw):
    if __package__:
        from . import classroom11hb as hb
    else:
        import classroom11hb as hb
    if pin(raw) != HB_PIN:
        raise ValueError('unconfirmed classroom archive')
    report = json.loads(raw)
    rows = bind(report, hb.receipts(report))
    keys = tuple(f'hb-{split}-{k}-{t}-{j}' for split in ('exam', 'transfer')
                 for k in range(24) for t in range(6) for j in range(4))
    if tuple(r[0] for r in rows) != keys:
        raise ValueError('missing, foreign or reordered HB lesson')
    result = []
    for i, syllabus in enumerate((local(), rows[:24], rows[576:600])):
        with TemporaryDirectory() as work:
            result.append(exercise(1316+i, syllabus, Path(work), i == 0))
    return dict(source=pin(raw), records=pin(encode(rows)), count=len(rows),
                bought=sum(int(r[1]) for r in rows), spent=sum(r[2] for r in rows),
                score=sum(r[3] for r in rows), series=result)


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('internal recovery probe')
    print(encode(child(sys.argv[1], Path(sys.argv[2]))).decode())
