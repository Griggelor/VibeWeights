"""Explicit fact overrides and independently checked invitation corrections.

For the synthetic PT06S classroom. All writers of a session use this API
after initialization. The external check set is supplied by the experiment,
never by a turn of the dialogue. Its order is pinned at session creation.
"""
from dataclasses import asdict, replace
import json

import torch

from .apprentice06l import understand
from .dialog06s import Refused
from .dialogue_learning import canonical, pin, require
from .environment import identifier
from .lesson_de import Lesson
from .link_chat import NAMES, UNKNOWN
from .link_weights import KINDS, Links
from .network06n import episode
from .perception06n import Sensor
from .phrasing06 import name
from .qwen3_fragments import _hash
from .relearn06r import _apply, _assess, _read, _setup
from .social_learning import INVITE_THRESHOLD, SELF_THRESHOLD
from .social_revisions import history


def assess(value):
    """The verifier sees text only. It never picks an owner."""
    require(isinstance(value, str) and name(value) == value, "one canonical value")
    def judge(outputs):
        values = [s for s in outputs if s != UNKNOWN and not s.endswith("?")]
        ok = values == [value]
        return ok, float(ok)
    return judge


def _active(events):
    entries = {}
    for number, item in enumerate(events, 1):
        if item["type"] == "withdraw":
            require(item["target"] in entries, "invalid retraction")
            del entries[item["target"]]
        else:
            entries[number] = item
    return entries


def _facts(events):
    bank = Links()
    for entry in _active(events).values():
        if entry["type"] == "local":
            bank = bank.revise(Lesson(**entry["fact"]))
    return bank


class Classroom:
    """Single-writer diagnostic session. Independent checks are predeclared."""

    def __init__(self, pop, sensor, session, controls=(), *, review="after"):
        _setup(pop)
        require(type(sensor) is Sensor and pop.impulse_source_sha256 == sensor.identity,
                "sensor identity")
        self.pop, self.sensor = pop, sensor
        self.db, self.session = pop.db, identifier(session)
        require(review in ("after", "before", "both"), "unknown review method")
        self.review = review
        self.controls = {}
        for question, value in controls:
            pos, _ = self.identify(question)
            assess(value)
            self.controls.setdefault(pos, []).append((question, value))
        self.last = {}
        self.db.execute("""CREATE TABLE IF NOT EXISTS scope_events06s(
            session TEXT NOT NULL, number INTEGER NOT NULL, event TEXT NOT NULL,
            previous TEXT NOT NULL, sha TEXT NOT NULL, PRIMARY KEY(session,number))""")
        self.db.execute("""CREATE TABLE IF NOT EXISTS scope_tip06s(
            session TEXT PRIMARY KEY, number INTEGER NOT NULL, sha TEXT NOT NULL)""")
        self.db.execute("BEGIN IMMEDIATE")
        try:
            if self._tip() is None:
                self._append(0, "", dict(type="origin", population=pin(pop.spec),
                                         checks=self._schedule()))
            self._load()
            self.db.commit()
        except BaseException:
            self.db.rollback()
            raise

    def _schedule(self):
        return pin([self.review, sorted(self.controls.items())])

    def _tip(self):
        return self.db.execute("SELECT number,sha FROM scope_tip06s WHERE session=?",
                               (self.session,)).fetchone()

    def _heads(self):
        rows = [self.db.execute(f"SELECT * FROM {table} WHERE session=? "
                                "ORDER BY owner, revision, episode, sha", (self.session,)).fetchall()
                for table in ("social_heads_v1", "social_reception_heads_v1")]
        return pin(rows)

    def _append(self, number, previous, item):
        item["heads"] = self._heads()
        sha = pin([self.session, number, previous, item])
        self.db.execute("INSERT INTO scope_events06s VALUES(?,?,?,?,?)",
                        (self.session, number, canonical(item), previous, sha))
        self.db.execute("INSERT OR REPLACE INTO scope_tip06s VALUES(?,?,?)",
                        (self.session, number, sha))

    def _load(self):
        chain = history(self.db, self.session)
        require(chain and chain[-1][0] == self.pop.spec, "changed population")
        for peer in self.pop.cores.values():
            peer.assert_live()
        rows = self.db.execute("SELECT number,event,previous,sha FROM scope_events06s "
                               "WHERE session=? ORDER BY number", (self.session,)).fetchall()
        require(rows and self._tip() == (len(rows)-1, rows[-1][-1]), "incomplete scope journal")
        events, previous = [], ""
        for i, (n, raw, prior, sha) in enumerate(rows):
            item = json.loads(raw)
            require(n == i and prior == previous and pin([self.session, n, prior, item]) == sha,
                    "changed scope journal")
            if n == 0 or item["type"] == "topic":
                require(item["checks"] == self._schedule(), "changed control schedule")
            if n == 0:
                require(item["population"] == pin(self.pop.spec), "changed scope origin")
            else:
                for uid, digest in item.get("evidence", []):
                    _read(self.db, self.session, uid, digest)
                events.append(item)
            previous = sha
        require(item["heads"] == self._heads(), "heads changed outside classroom")
        return events, pin([previous, self._schedule()])

    def version(self):
        return self._load()[1]

    _material = staticmethod(_facts)

    def _commit(self, version, item, effect=None):
        require(not self.db.in_transaction, "another transaction is active")
        self.db.execute("BEGIN IMMEDIATE")
        try:
            events, current = self._load()
            require(current == version, "stale proposal")
            for uid, digest in item.get("evidence", []):
                _read(self.db, self.session, uid, digest)
            number = len(events) + 1
            self._material(events + [item])  # Validate the resulting material before any head writes.
            if effect:
                item["updates"] = effect(events, number)
            self._append(number, self._tip()[1], item)
            self.db.commit()
            return number
        except BaseException:
            self.db.rollback()
            raise

    def _surface(self, text):
        """Question sent to a frozen reader. PT06S always uses the input verbatim."""
        return text

    def identify(self, text):
        x = self.sensor.impulse(text)
        if x[-1]:
            raise Refused("Die Frageform ist unbekannt oder mehrdeutig.")
        pos = x.index(1.)
        active = [p for p in self.pop.cores if
                  float(self.pop._head(self.session, p, "")[0][pos]) > SELF_THRESHOLD]
        require(len(active) == 1, "one active reader required")
        reader = self.pop.cores[active[0]]
        reader.assert_live()
        q = understand(reader._profile.grammar, text).result
        require(q and q.action == "ask" and q.kind in KINDS[:8] and q.key and q.world,
                "unrecognized question")
        return pos, q

    def _uid(self):
        # Even rejected applications leave frozen social measurements in the journal.
        n = self.db.execute("SELECT COALESCE(MAX(rowid),0) FROM social_episodes_v1").fetchone()[0]
        return f"scope06s-{n+1}"

    def diagnose(self, text, value):
        """Single classroom answer path. Internal evidence only, never automatic release."""
        events, _ = self._load()
        text = self._surface(text)
        _, q = self.identify(text)
        judge = assess(value)
        local = self._material(events).answer(q)
        if local is not None:
            return dict(source="local", correct=local == value, calls=0,
                        members=[], answers=[local], released=None)
        else:
            r = episode(self.pop, self.sensor, self.session, self._uid(), text, judge)
            return dict(source="social", correct=r["verified"], calls=r["core_calls"],
                        members=r["members"], released=r["released"],
                        answers=[s for s in r["candidate"] if s != UNKNOWN and not s.endswith("?")])

    def check(self, text, value):
        self.last = self.diagnose(text, value)
        return self.last["correct"]

    def local(self, text, value, version):
        original, text = text, self._surface(text)
        pos, q = self.identify(text)
        assess(value)
        fact = replace(q, action="teach", value=value)
        item = dict(type="local", pos=pos, fact=asdict(fact))
        if original != text:
            item["projection"] = [[original, text]]
        return self._commit(version, item)

    def _outgoing(self, owner, pos):
        return {p:float(self.pop._head(self.session, owner, p)[0][pos])
                for p in sorted(self.pop.cores) if p != owner}

    def topic(self, pairs, version):
        self.last = dict(calls=0, oracle_calls=0, outcomes=[])
        events, current = self._load()
        require(current == version and len(pairs) == 2, "stale or incomplete lesson")
        originals = [question for question, _ in pairs]
        pairs = [(self._surface(question), value) for question, value in pairs]
        pos, first = self.identify(pairs[0][0])
        # A retraction never lets a later teacher select a different witness.
        used = sum(e["type"] == "topic" and e["pos"] == pos for e in events)
        count = 2 if self.review == "both" else 1
        checks = self.controls.get(pos, ())[count*used:count*(used+1)]
        if len(checks) != count:
            raise Refused("Für diese Form fehlen unabhängige Gegenproben.")
        examples = [*pairs, *checks]
        addresses, bank = set(), self._material(events)
        for text, value in examples:
            coord, q = self.identify(text)
            assess(value)
            if (coord != pos or q.kind != first.kind or {q.world, q.key} & addresses
                    or bank.answer(q) is not None):
                raise Refused("Lehrbeispiele und Kontrollfälle müssen unabhängig und frei von Ausnahmen sein.")
            addresses.update((q.world, q.key))
        evidence, route, ids = [], None, {}
        order = list(range(len(examples)))
        if self.review != "after":
            order = order[2:] + order[:2]
        for i in order:
            text, value = examples[i]
            uid = self._uid()
            records, status, candidate = _assess(self.pop, self.sensor, self.session,
                                                  uid, text, assess(value), 0)
            self.last["calls"] += sum(r["core_calls"] for r in records)
            self.last["oracle_calls"] += sum(r["oracle_calls"] for r in records)
            self.last["outcomes"].append(status)
            if not candidate or (route and candidate != route):
                if i >= 2:
                    raise Refused("Die unabhängige Gegenprobe bestätigt den Wechsel nicht.")
                raise Refused("Die Beispiele belegen keinen eindeutigen Partnerwechsel.")
            route = candidate
            ids[i] = uid
            evidence.extend([[r["episode"], _hash({k:v for k,v in r.items() if k != "historical"})]
                             for r in records])
        teaching_ids = [ids[0], ids[1]]
        item = dict(type="topic", pos=pos, kind=first.kind, route=route, ids=teaching_ids,
                    check=ids[2], witnesses=[ids[i] for i in range(2, len(examples))],
                    evidence=evidence, checks=self._schedule(),
                    prior=self._outgoing(route[0], pos))
        if any(a != b for a, (b, _) in zip(originals, pairs)):
            item["projection"] = [[a, b] for a, (b, _) in zip(originals, pairs)]
        x = torch.tensor(self.sensor.impulse(pairs[0][0]), dtype=torch.float32)
        def apply(events, number):
            return _apply(self.pop, self.session, x, pos, route, teaching_ids)
        return self._commit(version, item, apply)

    def _target(self, number):
        events, _ = self._load()
        active = _active(events)
        if type(number) is not int or number not in active:
            raise Refused("Dafür gibt es keine aktive Korrektur.")
        return active[number]

    def describe_active(self):
        events, _ = self._load()
        return [self._describe(n, item) for n, item in _active(events).items()]

    def preview(self, number):
        return self._describe(number, self._target(number))

    @staticmethod
    def _describe(number, item):
        if item["type"] == "local":
            f = item["fact"]
            return (f"Ereignis {number} betrifft nur {NAMES[f['kind']]} "
                    f"für {f['key']} in {f['world']}.")
        return f"Ereignis {number} betrifft die Partnerwahl der ganzen Frageform für {NAMES[item['kind']]}."

    def _restore(self, events, number, item):
        """Rebuild this one coordinate from its origin and surviving decisions.

        A zero step then an exact assignment with unit rate implements a
        checkpoint restore through the append-only head API. No other
        coordinate or episode is rewritten. Reapply only matching transitions.
        """
        pos = item["pos"]
        original = next(e for e in events if e["type"] == "topic" and e["pos"] == pos)
        owner = original["route"][0]
        x = torch.zeros(self.sensor.width, dtype=torch.float32)
        x[pos] = 1.
        changes = []
        current = self._outgoing(owner, pos)
        for p, score in original["prior"].items():
            if current[p] == score:
                continue
            for value in ([0., score] if score else [0.]):
                u = self.pop._update(self.session, f"scope06s-restore-{number}", owner, p, x, value, 1.)
                changes.append(dict(u, mode="restore"))
        require(self._outgoing(owner, pos) == original["prior"], "restore failed")
        for action in _active(events + [item]).values():
            if action["type"] != "topic" or action["pos"] != pos:
                continue
            reader, _, destination = action["route"]
            invited = [p for p,v in self._outgoing(owner, pos).items() if v > INVITE_THRESHOLD]
            # The destination beat *all* eligible alternatives when confirmed.
            # An earlier withdrawal may change the source of the transition.
            require(reader == owner and len(invited) == 1, "unsupported route replay")
            if invited != [destination]:
                route = [owner, invited[0], destination]
                changes.extend(_apply(self.pop, self.session, x, pos, route, action["ids"]))
        return changes

    def withdraw(self, event_id, version):
        target = self._target(event_id)
        item = dict(type="withdraw", pos=target["pos"], target=event_id)
        def restore(events, number):
            return self._restore(events, number, item)
        return self._commit(version, item, restore if target["type"] == "topic" else None)
