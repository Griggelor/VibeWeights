"""One authoritative SQLite history for several FG cases and successive learned policies."""
from contextlib import closing
from dataclasses import astuple, dataclass, replace
import json
import sqlite3

from .assess11fa import encode, pin
from .corroborate11dn import _name
from .reopen11fg import Event, Reliability, Timeline


@dataclass(frozen=True, slots=True)
class Entry:
    kind: str
    slot: int
    binding: str
    clock: int
    source: str
    evidence: str
    agrees: bool | None = None

    def __post_init__(self):
        if (type(self.kind) is not str or self.kind not in ('report', 'transfer', 'revoke', 'learn')
                or type(self.slot) is not int or type(self.binding) is not str
                or type(self.clock) is not int or self.clock < 0
                or (type(self.agrees) is not bool if self.kind == 'report' else self.agrees is not None)):
            raise ValueError('invalid event fields')
        _name(self.source)
        _name(self.evidence)


@dataclass(frozen=True, slots=True)
class State:
    tip: str
    root: str
    policies: tuple
    # Each slot independently owns an authority, a generation and the FG observations.
    slots: tuple
    used: tuple = ()
    policy: int = 0

    def token(self, i):
        if type(i) is not int or not 0 <= i < len(self.slots):
            raise ValueError('unknown case')
        owner, generation, timeline = self.slots[i]
        return pin(encode([self.root, i, owner, generation, pin(timeline.pack()), self.policy,
                           astuple(self.policies[self.policy])]))

    def advance(self, item):
        if type(item) is not Entry or item.evidence in self.used:
            raise ValueError('unknown or reused evidence')
        policy, slots = self.policy, list(self.slots)
        i = item.slot
        if item.kind == 'learn':
            policy += 1
            if (i != -1 or item.binding != self.tip or item.source != 'host'
                    or item.clock != policy or policy >= len(self.policies)):
                raise ValueError('unconfirmed policy')
        else:
            if self.token(i) != item.binding:
                raise ValueError('stale or foreign jurisdiction')
            owner, generation, timeline = slots[i]
            if item.kind == 'report':
                if item.source != owner:
                    raise ValueError('wrong witness')
                timeline = timeline.advance(timeline.revision,
                    Event(item.source, item.evidence, item.clock, item.agrees))
                self.policies[policy].hold(timeline)
            else:
                floor = max((x.observed for x in timeline.events), default=timeline.closed)
                if item.clock <= floor:
                    raise ValueError('old handover')
                if item.kind == 'revoke':
                    if item.source != owner:
                        raise ValueError('wrong revocation')
                    owner = None
                else:
                    if item.source == owner or item.source not in dict(self.policies[policy].sources):
                        raise ValueError('invalid successor')
                    owner = item.source
                generation += 1
                timeline = replace(timeline, events=(), closed=item.clock)
            slots[i] = owner, generation, timeline
        child = pin(encode([self.tip, astuple(item)]))
        return State(child, self.root, self.policies, tuple(slots), (*self.used, item.evidence), policy)

    def _answer(self, parent, scope, text, cue):
        if pin(parent.pack()) != self.slots[0][2].parent:
            raise ValueError('wrong council')
        original = parent.ask(scope, text, cue, *parent.school.terms)
        for owner, _, timeline in self.slots:
            if timeline.case.key == (original.world, cue):
                if owner is None or not timeline.active():
                    return replace(original, answer=None, reason='awaiting-witness')
                return timeline.ask(parent, self.policies[self.policy], scope, text, cue)
        return original


class Journal:
    """The host owns the database head. No snapshot can republish a stale answer."""
    def __init__(self, path, bases, policies):
        if (type(bases) is not tuple or not bases or type(policies) is not tuple or not policies
                or any(type(t) is not Timeline or t.events for t in bases)
                or len({t.case.key for t in bases}) != len(bases)
                or len({t.parent for t in bases}) != 1
                or any(type(p) is not Reliability for p in policies)):
            raise ValueError('invalid case set')
        names = {s for p in policies for s, _ in p.sources}
        if 'first' not in names or any(set(dict(p.sources)) != names for p in policies):
            raise ValueError('incompatible policies')
        for t in bases:
            graph = dict(t.paths)
            if any(s not in graph or set(graph[s]) & set(graph[t.origin]) for s in names):
                raise ValueError('unusable witness')
        genesis = pin(encode(['gi-1', [pin(t.pack()) for t in bases], list(map(astuple, policies))]))
        self.initial = State(genesis, genesis, policies, tuple(('first', 0, t) for t in bases))
        self.path = path

    def connect(self):
        return sqlite3.connect(self.path, timeout=5)

    def create(self):
        with closing(self.connect()) as db, db:
            db.execute('BEGIN IMMEDIATE')
            db.execute('CREATE TABLE head(id INTEGER PRIMARY KEY CHECK(id=1), revision INTEGER, tip TEXT)')
            db.execute('CREATE TABLE events(seq INTEGER PRIMARY KEY, body BLOB NOT NULL)')
            db.execute('INSERT INTO head VALUES (1,0,?)', (self.initial.tip,))
            return self._read(db)

    def _read(self, db):
        result = self.initial
        for seq, raw in db.execute('SELECT seq,body FROM events ORDER BY seq'):
            if seq != len(result.used)+1 or type(raw) is not bytes:
                raise ValueError('event sequence gap')
            try:
                entry = Entry(*json.loads(raw))
            except (TypeError, ValueError) as err:
                raise ValueError('malformed journal') from err
            if encode(astuple(entry)) != raw:
                raise ValueError('noncanonical journal')
            result = result.advance(entry)
        if db.execute('SELECT * FROM head').fetchall() != [(1, len(result.used), result.tip)]:
            raise ValueError('unconfirmed journal')
        return result

    def read(self):
        with closing(self.connect()) as db, db:
            db.execute('BEGIN')
            return self._read(db)

    def ask(self, parent, scope, text, cue):
        return self.read()._answer(parent, scope, text, cue)

    def append(self, previous, item):
        with closing(self.connect()) as db, db:
            db.execute('BEGIN IMMEDIATE')
            current = self._read(db)
            if type(previous) is not str or previous != current.tip:
                raise ValueError('stale host anchor')
            child = current.advance(item)
            n = len(child.used)
            db.execute('INSERT INTO events VALUES(?, ?)', (n, encode(astuple(item))))
            db.execute('UPDATE head SET revision=?, tip=? WHERE id=1', (n, child.tip))
            if self._read(db) != child:
                raise ValueError('incomplete publication')
            return child
