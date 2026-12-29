"""Optional, revision-bound scope reservations and grouped FC reviews.

The host supplies the exact current reviews and explicit withdrawal pins.
EX is authoritative. A snapshot is for one batch at its stated revision.
"""
from dataclasses import dataclass, replace

from .assess11fa import encode, pin
from .portfolio11eu import assemble
from .registry11ex import Portfolio, Registry
from .resume11fc import MAX_PAYLOAD
from .review11fc import Review
from .world11eh import tokens


@dataclass(frozen=True, slots=True)
class Snapshot:
    portfolio: Portfolio
    version: int
    fc_version: int
    status: str
    stamp: str | None = None
    held: tuple = ()
    missing: tuple = ()

    def ask(self, scope, text, cue):
        if self.status not in ('verified', 'empty'):
            raise ValueError('unverified scope')
        result = self.portfolio.branch.ask(scope, text, cue)
        if result.answer is None:
            return result
        if (result.world, cue) in self.held:
            return replace(result, answer=None, reason='review')
        if self.missing and tokens(text).intersection(self.missing):
            return replace(result, answer=None, reason='open_scope')
        return result


def _anchors(s, events, requested):
    # Only a verified, explicit withdrawal in this parent's lifetime counts.
    # A source change or correction alone must never create a reservation.
    if not requested:
        return ()
    history = events[s.parent_revision:]
    withdrawn = {e[2] for e in history if e[0] == 'withdraw'}
    if not set(requested) <= withdrawn:
        raise ValueError('not withdrawn under current parent')
    receipts = {e[2]['pin']: e[3].encode('ascii') for e in history
                if e[0] == 'admit' and e[2]['pin'] in requested}
    current = s.branch.active.council.school.router
    covered = {word for word, _, n in current.weights if n >= 2}
    base = s.branch.base
    anchors = set()
    for member in requested:
        if member not in receipts:
            raise ValueError('missing withdrawal evidence')
        branch = assemble(base, (receipts[member],), (member,))
        for word, world, n in branch.active.council.school.router.weights:
            if world not in base.council.school.router.labels and n >= 2:
                anchors.add(word)
    return tuple(sorted(anchors - covered))


@dataclass(frozen=True, slots=True)
class Scope:
    reviews: tuple = ()
    withdrawn: tuple = ()

    def __post_init__(self):
        if (type(self.reviews) is not tuple or any(type(r) is not Review for r in self.reviews)
                or len({r.case.key for r in self.reviews}) != len(self.reviews)
                or type(self.withdrawn) is not tuple or any(type(k) is not str for k in self.withdrawn)
                or len(set(self.withdrawn)) != len(self.withdrawn)):
            raise ValueError('invalid or duplicate scope entry')

    def _candidate(self, registry, s, events, version, fc_version):
        if s.pending or s.selection or not (self.reviews or self.withdrawn):
            raise ValueError('expected closed revision and nonempty scope')
        held, payloads = [], []
        for review in sorted(self.reviews, key=lambda r: r.member):
            payload = review.payload(s)
            # Same verifier as Review.bind, without re-entering the DB lock.
            if not review.gate(registry)._valid(s, review.member, payload):
                raise ValueError('invalid FC review')
            payloads.append(payload.decode('ascii'))
            if review.action == 'hold':
                held.append(review.case.key)
        missing = _anchors(s, events, self.withdrawn)
        body = encode([fc_version, payloads, sorted(self.withdrawn), missing])
        if len(body) > MAX_PAYLOAD:
            raise ValueError('scope too large')
        return Snapshot(s, version, fc_version, 'verified', _stamp(s.tip, version, body),
                        tuple(held), missing), body

    def read(self, registry):
        return self._run(registry)

    def bind(self, registry, previous):
        """Replace the complete group. Omission explicitly releases an entry."""
        return self._run(registry, 'bind', previous)

    def detach(self, registry, previous):
        return self._run(registry, 'detach', previous)

    def observe(self, registry, scope, text, cue):
        view = self.read(registry)
        return view.ask(scope, text, cue), view.status

    def _run(self, registry, op=None, previous=None):
        if type(registry) is not Registry:
            raise ValueError('expected EX registry')
        with registry._authority() as (db, raw, tip):
            state, events = registry._verified(raw, tip)
            s = state.snapshot(registry._cache(state, events))
            fc_version, occupied = _single(db, tip)
            row = _load(db)
            version, stored_tip, body, stamp = row
            if op is not None:
                if (type(previous) is not Snapshot or type(previous.version) is not int
                        or type(previous.fc_version) is not int or previous.fc_version != fc_version
                        or previous.version != version or previous.portfolio.tip != tip
                        or previous.stamp != stamp):
                    raise ValueError('stale scope revision')
                if occupied:
                    raise ValueError('detach single FC assessment first')
                if op == 'bind':
                    view, body = self._candidate(registry, s, events, version + 1, fc_version)
                else:
                    body = b''
                    view = Snapshot(s, version + 1, fc_version, 'empty', _stamp(tip, version + 1, body))
                db.execute('''CREATE TABLE IF NOT EXISTS scope11fi(
                    id INTEGER PRIMARY KEY CHECK(id=1), version INTEGER NOT NULL,
                    tip TEXT NOT NULL, payload BLOB NOT NULL, stamp TEXT NOT NULL)''')
                record = (view.version, tip, body, view.stamp)
                db.execute('INSERT OR REPLACE INTO scope11fi VALUES(1,?,?,?,?)', record)
                registry._check_record(db, raw, tip)
                if _load(db) != record or _single(db, tip) != (fc_version, occupied):
                    raise ValueError('scope did not advance')
                return view
            if occupied:
                return Snapshot(s, version, fc_version, 'rejected', stamp)
            if not body:
                return Snapshot(s, version, fc_version, 'empty', stamp)
            if stored_tip != tip:
                return Snapshot(s, version, fc_version, 'stale', stamp)
            try:
                view, rebuilt = self._candidate(registry, s, events, version, fc_version)
            except ValueError:
                return Snapshot(s, version, fc_version, 'rejected', stamp)
            return view if body == rebuilt else Snapshot(s, version, fc_version, 'rejected', stamp)


def _stamp(tip, version, payload):
    return pin(encode(['vw-fi-1', tip, version, pin(payload)]))


def _load(db):
    if not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='scope11fi'").fetchone():
        return 0, None, b'', None
    row = db.execute('SELECT version,tip,payload,stamp FROM scope11fi WHERE id=1').fetchone()
    if (not row or type(row[0]) is not int or row[0] < 1 or type(row[1]) is not str
            or type(row[2]) is not bytes or _stamp(row[1], row[0], row[2]) != row[3]):
        raise ValueError('damaged scope record')
    return row


def _single(db, tip):
    # A bind-detach cycle in the FC slot also invalidates the FI group.
    if not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='assessment11fc'").fetchone():
        return 0, False
    row = db.execute('SELECT version,tip,member FROM assessment11fc WHERE id=1').fetchone()
    if not row or type(row[0]) is not int or row[0] < 1:
        raise ValueError('damaged FC version')
    return row[0], row[1] == tip and row[2] is not None
