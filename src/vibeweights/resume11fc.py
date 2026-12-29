"""Optional, host-verified assessment on one EX portfolio.

The host owns the SQLite file, plan, source declarations and verifier. Use
admit() for every receipt subject to FC freshness checks. EX remains readable
without FC. Direct EX writes advance its tip and invalidate any assessment.
"""
from dataclasses import asdict, dataclass
from hashlib import sha256
import json

from .durable11er import _hash, _pack
from .registry11ex import Portfolio, Registry
from .retention11eq3 import _LIMIT
from .world11eh import tokens

MAX_PAYLOAD = 1 << 20


@dataclass(frozen=True, slots=True)
class View:
    portfolio: Portfolio
    version: int
    member: str | None = None
    payload: bytes | None = None
    status: str = 'empty'


def _evidence(raw):
    # Only called on receipts already verified by EX. Derived active heads,
    # row positions, parent snapshots and link numbering cannot renew evidence.
    data = json.loads(raw)
    # EQ3 alone defines context identity by token set (discovery11eq).
    # Preserve the cue, role, source and focus exactly.
    def key(row):
        return _pack([sorted(tokens(row[0])), *row[1:]]).decode()
    return _hash([sorted(key(row) for row in data[group])
                  for group in ('training', 'checks')])


def _stamp(version, revision, tip, member, payload):
    return _hash(['vw-fc-1', version, revision, tip, member, sha256(payload).hexdigest()])


def _save(db, raw, portfolio, version, member=None, payload=b''):
    db.execute('''CREATE TABLE IF NOT EXISTS assessment11fc(
        id INTEGER PRIMARY KEY CHECK(id=1), version INTEGER NOT NULL,
        revision INTEGER NOT NULL, tip TEXT NOT NULL, member TEXT,
        payload BLOB NOT NULL, stamp TEXT NOT NULL)''')
    fields = (version, portfolio.revision, portfolio.tip, member, payload)
    record = (*fields, _stamp(*fields))
    db.execute('INSERT OR REPLACE INTO assessment11fc VALUES(1,?,?,?,?,?,?)', record)
    actual = db.execute('SELECT version,revision,tip,member,payload,stamp FROM assessment11fc WHERE id=1')
    if actual.fetchone() != record:
        raise ValueError('assessment did not advance')
    Registry._check_record(db, raw, portfolio.tip)
    return View(portfolio, version, member, payload, 'verified') if member else View(portfolio, version)


class Resume:
    """verify(portfolio, member, payload) is a pure, local host predicate.

    Require an explicit True. Do not reenter SQLite from the verifier.
    A new read always replays EX and checks the current candidate again.
    """

    def __init__(self, registry, verify):
        if type(registry) is not Registry or not callable(verify):
            raise ValueError('expected EX registry and verifier')
        self._course = registry
        self._verify = verify

    def _valid(self, s, member, payload):
        if (type(member) is not str or member not in s.members or type(payload) is not bytes
                or not 0 < len(payload) <= MAX_PAYLOAD or s.pending or s.selection):
            return False
        try:
            return self._verify(s, member, payload) is True
        except ValueError:
            return False

    def _load(self, db, s):
        if not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='assessment11fc'").fetchone():
            return View(s, 0)
        row = db.execute('SELECT version,revision,tip,member,payload,stamp FROM assessment11fc WHERE id=1').fetchone()
        if not row or type(row[0]) is not int or row[0] < 1:
            raise ValueError('damaged assessment version')
        version, revision, tip, member, payload, stamp = row
        if type(payload) is not bytes or _stamp(*row[:-1]) != stamp:
            return View(s, version, status='rejected')
        if member is None and not payload:
            return View(s, version)
        if revision != s.revision or tip != s.tip:
            return View(s, version, status='stale')
        if not self._valid(s, member, payload):
            return View(s, version, status='rejected')
        return View(s, version, member, payload, 'verified')

    def read(self):
        return self._run()

    def bind(self, view, member, payload):
        return self._run('bind', view, member, payload)

    def detach(self, view):
        return self._run('detach', view)

    def withdraw(self, view):
        """Explicit host decision. Remove only the currently verified member."""
        return self._run('withdraw', view)

    def admit(self, view, raw, generations, *, replaces=None):
        """Issue and consume an EX selection atomically on the declared generation vector."""
        return self._run('admit', view, raw, generations, replaces)

    def _run(self, op=None, view=None, *args):
        course = self._course
        with course._authority() as (db, raw, tip):
            state, events = course._verified(raw, tip)
            s = state.snapshot(course._cache(state, events))
            current = self._load(db, s)
            if op is None:
                return current
            if (type(view) is not View or type(view.portfolio) is not Portfolio
                    or type(view.version) is not int or type(view.portfolio.revision) is not int
                    or view.version != current.version or view.portfolio.tip != s.tip
                    or view.portfolio.revision != s.revision or view.status != current.status
                    or view.member != current.member or view.payload != current.payload):
                raise ValueError('stale assessment view')
            version = current.version + 1
            if op == 'bind':
                if not self._valid(s, *args):
                    raise ValueError('invalid assessment')
                return _save(db, raw, s, version, *args)
            if op == 'detach':
                return _save(db, raw, s, version)

            def apply(event):
                state.apply(event)
                events.append(event)

            if op == 'withdraw':
                if current.status != 'verified':
                    raise ValueError('no verified assessment')
                apply(['withdraw', s.revision, current.member])
            elif op == 'admit':
                receipt, generations, replaces = args
                if type(receipt) is not bytes or len(receipt) > _LIMIT:
                    raise ValueError('invalid delivery')
                if (type(generations) is not tuple or generations != s.generations
                        or any(type(pair) is not tuple or type(pair[0]) is not str
                               or type(pair[1]) is not int for pair in generations)):
                    raise ValueError('stale source inventory')
                apply(['select', s.revision, sha256(receipt).hexdigest(), replaces])
                apply(['admit', state.revision, asdict(state.selection), receipt.decode('ascii')])
                identity = _evidence(receipt)
                if any(_evidence(e[3]) == identity for e in events[:-2] if e[0] == 'admit'):
                    raise ValueError('reused evidence')
            else:
                raise ValueError('unknown assessment operation')
            updated = _pack(events)
            db.execute('UPDATE course SET raw=?,tip=? WHERE id=1', (updated, state.tip))
            view = _save(db, updated, state.snapshot(s.repaired), version)
            course._cache(state, events)
            return view
