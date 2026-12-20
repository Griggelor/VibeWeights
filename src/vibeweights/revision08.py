"""Time-scoped evidence on KnowledgeLedger with disposable PT08A weight pages.

Trusted host only. The caller supplies source origins and the logical clock.
The generic ledger deliberately sees OBSERVED records, never permanent VERIFIED
facts. This adapter enforces evidence, time and dependency validity at read time.
"""
from contextlib import contextmanager
from dataclasses import asdict, dataclass
from hashlib import sha256
import json

from .abi import ContractError
from .environment import identifier
from .knowledge import Access, integer
from .lesson_de import Lesson
from .lesson_weights import canonical
from .link_de import _checked_name
from .link_weights import KINDS


def check(ok, reason):
    if not ok:
        raise ContractError(reason)


@dataclass(frozen=True)
class Witness:
    source: str
    origin: str
    fact: Lesson
    observed: int


def address(world, path, key):
    check(type(path) is tuple and 1 <= len(path) <= 16 and
          all(k in KINDS[:8] for k in path), "invalid relation path")
    check(all(type(x) is str and _checked_name(x) == x for x in (world, key)),
          "noncanonical name")
    return "pt08." + sha256(canonical([world, path, key])).hexdigest()


def validate(fact):
    check(type(fact) is Lesson and fact.action == "teach" and
          type(fact.value) is str and _checked_name(fact.value) == fact.value,
          "atomic lesson required")
    address(fact.world, (fact.kind,), fact.key)


def supported(witnesses, now):
    check(type(witnesses) is tuple and 2 <= len(witnesses) <= 8, "need independent evidence")
    sources, origins = set(), set()
    for w in witnesses:
        check(type(w) is Witness, "invalid witness")
        validate(w.fact)
        sources.add(identifier(w.source))
        origins.add(identifier(w.origin))
        check(integer(w.observed, 0) <= now, "future evidence")
        check(w.fact == witnesses[0].fact, "conflicting evidence")
    check(len(sources) == len(origins) == len(witnesses), "shared origin or source")
    return witnesses[0].fact


class RevisionBook:
    """One private expert, explicit world and logical time. No simulation import."""
    topic = "pt08.revision"

    def __init__(self, ledger, expert, classroom=None):
        self.ledger, self.db = ledger, ledger.db
        self.classroom = classroom
        check(classroom is None or classroom.db is self.db, "shared connection required")
        self.access = Access(expert)
        self.scope = "private:" + expert
        check(not self.db.in_transaction, "idle ledger required")
        self.db.execute("""CREATE TABLE IF NOT EXISTS pt08_clock(
            scope TEXT PRIMARY KEY, tick INTEGER NOT NULL)""")

    @contextmanager
    def _at(self, tick):
        integer(tick, 0)
        check(not self.db.in_transaction, "nested revision")
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            row = self.db.execute("SELECT tick FROM pt08_clock WHERE scope=?", (self.scope,)).fetchone()
            check(not row or row[0] <= tick, "clock reversal")
            if not row or tick > row[0]:
                self.db.execute("INSERT OR REPLACE INTO pt08_clock VALUES(?,?)", (self.scope, tick))
            yield

    def _append(self, data, expected, parents=(), retired=False):
        if expected is not None:
            integer(expected)
        key = address(data["world"], tuple(data["path"]), data["key"])
        return self.ledger._store_locked(
            self.access, scope=self.scope, key=key, topic=self.topic,
            values=list(canonical(data)), source="pt08.host", expected=expected,
            parents=parents, status="INVALIDATED" if retired else "OBSERVED").id

    def teach(self, witnesses, *, tick, until, expected=None):
        with self._at(tick):
            fact = supported(witnesses, tick)
            check(integer(until) > tick, "empty validity")
            return self._append(dict(world=fact.world, path=[fact.kind], key=fact.key,
                                     value=fact.value, start=tick, until=until,
                                     evidence=[asdict(w) for w in witnesses]), expected)

    def _class_facts(self):
        from .scope06s import _active
        events, version = self.classroom._load()
        current = {}
        for number, item in _active(events).items():
            if item["type"] == "local":
                fact = Lesson(**item["fact"])
                key = address(fact.world, (fact.kind,), fact.key)
                current[key] = (number, fact)
        return current, version

    def from_class(self, number, version, other, *, tick, until, expected=None):
        """Require the effective lesson in the live classroom and a second receipt."""
        with self._at(tick):
            check(self.classroom is not None, "classroom required")
            facts, actual = self._class_facts()
            check(actual == version, "stale classroom proposal")
            number = integer(number)
            matches = [f for n, f in facts.values() if n == number]
            check(len(matches) == 1, "inactive lesson")
            witnesses = (Witness("classroom", "teacher", matches[0], tick), other)
            fact = supported(witnesses, tick)
            check(integer(until) > tick, "empty validity")
            session = self.classroom.session
            digest, = self.db.execute("SELECT sha FROM scope_events06s WHERE session=? AND number=?",
                                      (session, number)).fetchone()
            return self._append(dict(world=fact.world, path=[fact.kind], key=fact.key,
                                     value=fact.value, start=tick, until=until,
                                     lesson=[session, number, digest],
                                     evidence=[asdict(w) for w in witnesses]), expected)

    def _heads(self, tick):
        # Append-only, with parents always older than children. A topological
        # scan excludes descendants of any missing, revised or expired head.
        live, pending, facts = {}, {}, None
        rows = self.db.execute("""SELECT k.* FROM knowledge_v1 k
            JOIN knowledge_heads_v1 h ON h.id=k.id
            WHERE k.scope=? AND k.topic=? ORDER BY k.id""", (self.scope, self.topic))
        for row in rows:
            rec = self.ledger._record(row)
            if rec.status == "INVALIDATED":
                continue
            d = json.loads(bytes(rec.values))
            check(rec.status == "OBSERVED" and rec.source == "pt08.host" and
                  rec.key == address(d["world"], tuple(d["path"]), d["key"]) and
                  d["start"] <= tick, "inconsistent record")
            missing = tuple(p for p in rec.parents if p not in live)
            if missing:
                pending[rec.id] = missing
                continue
            if tick >= d["until"]:
                continue
            if "lesson" in d:
                check(self.classroom is not None, "classroom required")
                if facts is None:
                    facts, _ = self._class_facts()
                session, number, digest = d["lesson"]
                check(self.classroom.session == session, "wrong classroom")
                event = self.db.execute("SELECT sha FROM scope_events06s WHERE session=? AND number=?",
                                        (session, number)).fetchone()
                if event != (digest,) or facts.get(rec.key) != (
                        number, Lesson("teach", d["world"], d["path"][0], d["key"], d["value"])):
                    continue
            if rec.parents:
                a, b = (live[p] for p in rec.parents)
                check(self._join(a, b, d["start"]) == d, "inconsistent inference")
            else:
                witnesses = tuple(Witness(w["source"], w["origin"], Lesson(**w["fact"]),
                                          w["observed"]) for w in d["evidence"])
                fact = supported(witnesses, d["start"])
                check(fact == Lesson("teach", d["world"], d["path"][0], d["key"], d["value"])
                      and len(d["path"]) == 1, "inconsistent evidence")
            live[rec.id] = d
        return live, pending

    @staticmethod
    def _join(a, b, tick):
        check(a["world"] == b["world"] and a["value"] == b["key"], "unconnected facts")
        return dict(world=a["world"], path=a["path"] + b["path"], key=a["key"],
                    value=b["value"], start=tick, until=min(a["until"], b["until"]))

    def compose(self, left, right, *, tick, expected=None):
        with self._at(tick):
            live, _ = self._heads(tick)
            check(integer(left) in live and integer(right) in live, "unavailable parent")
            return self._append(self._join(live[left], live[right], tick), expected, (left, right))

    def withdraw(self, rid, *, tick):
        with self._at(tick):
            rec = self.ledger.read(rid, self.access)
            check(rec.scope == self.scope and rec.topic == self.topic and
                  rec.status == "OBSERVED", "unavailable withdrawal")
            return self._append(json.loads(bytes(rec.values)), rid, retired=True)

    def pending(self, tick):
        """Current derived record id -> direct invalid parents, including transitive fallout."""
        with self._at(tick):
            return self._heads(tick)[1]

    def project(self, tick):
        """Build a bounded read snapshot. A later write invalidates the snapshot."""
        from .pages08 import Pages
        with self._at(tick):
            live, pending = self._heads(tick)
            stamp = self._stamp()
        events, conclusions = [], {}
        for rid, d in live.items():
            path = tuple(d["path"])
            if len(path) == 1:
                fact = Lesson("teach", d["world"], path[0], d["key"], d["value"])
                events.append(dict(type="local", fact=asdict(fact)))
            else:
                conclusions[address(d["world"], path, d["key"])] = (rid, d["value"])
        return Projection(self, stamp, Pages(events), conclusions, pending)

    def _stamp(self):
        state = self.db.execute("""SELECT tick, (SELECT max(id) FROM knowledge_v1
            WHERE scope=? AND topic=?) FROM pt08_clock WHERE scope=?""",
            (self.scope, self.topic, self.scope)).fetchone()
        return state, self.classroom._tip() if self.classroom is not None else None


@dataclass(frozen=True)
class Projection:
    book: RevisionBook
    stamp: tuple
    pages: object
    conclusions: dict
    pending: dict

    def answer(self, world, path, key):
        check(self.book._stamp() == self.stamp, "stale projection")
        addr = address(world, path, key)
        if len(path) == 1:
            return self.pages.answer(Lesson("ask", world, path[0], key))
        item = self.conclusions.get(addr)
        return None if item is None else item[1]
