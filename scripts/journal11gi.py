"""Simulate confirmed handovers, revocations and SQLite recovery in fresh processes."""
from contextlib import closing
from dataclasses import astuple
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

if __name__ == '__main__' and sys.argv[1:]:
    sys.path[:0] = [str(Path(__file__).resolve().parents[1]/'src'), str(Path(__file__).resolve().parent)]
from vibeweights.assess11fa import Case, encode, pin
from vibeweights.journal11gi import Entry, Journal
from vibeweights.reopen11fg import Reliability
if __package__:
    from . import advice11gf as gf
else:
    import advice11gf as gf

fg = gf.fs.fg
ep = fg.ep


def policies():
    historical = [(truth, tuple((name, v == 1) for name, v in zip(('first', 'second'), c.votes) if v))
                  for c, _, _, truth, _ in gf.calibration()]
    return tuple(Reliability.fit(rows) for rows in (historical[:32], historical))


def inputs(folder, journal=Journal):
    spec = json.loads((folder/'input').read_bytes())
    parent = fg.Council.unpack((folder/'parent').read_bytes(), spec['pin'])
    bases = tuple(fg.open_case(parent, Case(*c)) for c in spec['cases'])
    return parent, journal(folder/'log.db', bases, policies())


def query(parent, journal):
    current = journal.read()
    answers = []
    for _, _, t in current.slots:
        a = journal.ask(parent, ep.SCOPE, ep.ROOTS[t.case.world], t.case.cue)
        answers.append((a.answer, a.reason))
    return [len(current.used), current.policy, current.tip, answers]


def child(folder, mode):
    if mode == '--open':
        return query(*inputs(folder))
    if mode != '--crash':
        raise ValueError('unknown probe')

    class Interrupted(Journal):
        def connect(self):
            db = super().connect()
            db.create_function('crash', 0, lambda: os._exit(73))
            db.execute('CREATE TEMP TRIGGER fail BEFORE UPDATE ON head BEGIN SELECT crash(); END')
            return db
    _, log = inputs(folder, Interrupted)
    previous = log.read()
    item = Entry(*json.loads((folder/'pending').read_bytes()))
    log.append(previous.tip, item)
    raise ArithmeticError('failed to interrupt')


def experiment(seed, folder):
    parent, state, _ = fg.fa.history('stable', seed)
    cases = fg.notices(seed, 'routine', parent, state)[:2]
    if len(cases) != 2:
        raise ValueError('need two open scopes')
    raw = parent.pack()
    (folder/'parent').write_bytes(raw)
    (folder/'input').write_bytes(encode(dict(pin=pin(raw), cases=list(map(astuple, cases)))))
    host, log = inputs(folder)
    reference = log.create()
    events, samples, sessions, rejected = [], [], [], []
    original = [host.ask(ep.SCOPE, ep.ROOTS[c.world], c.cue, *ep.TERMS).answer for c in cases]
    if not all(original):
        raise ArithmeticError('original case not served')

    def check():
        view = query(host, log)
        if log.read() != reference or parent.pack() != raw or host.pack() != raw:
            raise ArithmeticError('unconfirmed state or changed parent')
        samples.append(view)

    def commit(event):
        nonlocal reference
        child_state = reference.advance(event)
        if log.append(reference.tip, event) != child_state:
            raise ArithmeticError('publication diverged')
        reference = child_state
        events.append(astuple(event))
        check()

    def reject(item):
        try:
            log.append(reference.tip, item)
        except ValueError:
            if log.read() != reference:
                raise ArithmeticError('failed append changed state')
            rejected.append([len(events), astuple(item)])
            return
        raise ArithmeticError('accepted invalid evidence')

    def run_child(crash=False):
        result = subprocess.run([sys.executable, '-I', '-B', '-W', 'error',
                                 str(Path(__file__).resolve()), '--crash' if crash else '--open',
                                 str(folder)], cwd=folder, capture_output=True, timeout=30)
        if crash:
            if result.returncode != 73:
                raise ArithmeticError('unexpected process exit')
            return
        result.check_returncode()
        if result.stdout != encode(samples[-1])+b'\n':
            raise ArithmeticError('different published answers on restart')
        sessions.append(len(events))

    def local(kind, slot, clock, source, tag, vote=None):
        return Entry(kind, slot, reference.token(slot), clock, source, tag, vote)

    check()
    commit(local('report', 0, 11, 'first', 'a', True))
    commit(local('report', 1, 11, 'first', 'b', False))
    pending = local('report', 0, 19, 'first', 'late', True)
    commit(Entry('learn', -1, reference.tip, 1, 'host', 'new'))
    reject(pending)
    first = local('report', 0, 20, 'first', 'old', True)
    commit(local('transfer', 0, 12, 'second', 'handover'))
    reject(first)
    reject(local('report', 0, 12, 'second', 'before', True))
    reject(Entry('report', 1, reference.token(0), 13, 'first', 'other', True))
    commit(local('report', 0, 14, 'second', 'confirm', True))
    commit(local('report', 1, 14, 'first', 'fresh', True))
    run_child()
    revoke = local('revoke', 0, 15, 'second', 'removed')
    (folder/'pending').write_bytes(encode(astuple(revoke)))
    run_child(True)
    with closing(log.connect()) as db:
        if db.execute('SELECT count(*) FROM events').fetchone() != (6,):
            raise ArithmeticError('partial log published')
    run_child()
    commit(revoke)
    run_child()
    reject(local('report', 0, 16, 'second', 'expired', True))
    commit(local('transfer', 0, 17, 'first', 'return'))
    reject(first)
    reject(local('report', 0, 18, 'first', 'fresh', True))
    commit(local('report', 0, 18, 'first', 'renewed', True))
    run_child()
    expected = [(0, 0), (1, 0), (1, 1), (1, 0), (0, 0), (1, 0), (1, 1),
                (0, 1), (0, 1), (1, 1)]
    for row, flags in zip(samples, expected, strict=True):
        if [r[0] for r in row[3]] != [v if enabled else None for v, enabled in zip(original, flags)]:
            raise ArithmeticError('wrong serving path')
    return dict(seed=seed, bases=[json.loads(t.pack()) for _, _, t in log.initial.slots],
                original=original, events=events, samples=samples, rejected=rejected,
                sessions=sessions, interrupted=6)


def run(seeds=(1100, 1101)):
    cases = []
    for s in seeds:
        with TemporaryDirectory() as work:
            cases.append(experiment(s, Path(work)))
    return dict(schema='vw-gi-1', published=0, policy=list(map(astuple, policies())),
                source=gf.GF_PIN, series=cases)


if __name__ == '__main__':
    if len(sys.argv) == 1:
        result = run()
    elif len(sys.argv) == 3:
        result = child(Path(sys.argv[2]), sys.argv[1])
    else:
        raise SystemExit('unexpected arguments')
    print(encode(result).decode())
