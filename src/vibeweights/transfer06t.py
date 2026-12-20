"""Confirmed PT06N question forms on a fixed PT06S population.

Only the original question reaches the language learner. Projection never sees
the verifier, the expected answer or a requested owner. One writer per session.
"""
from hashlib import sha256

from .apprentice06l import render, understand
from .context06l import Observation
from .dialog06s import Dialog as Corrections, Refused
from .dialogue_learning import pin, require
from .induction06l import Form, MAX_FORMS, tokens
from .inquiry06n import Inquiry, _unique
from .link_de import parse
from .link_weights import Links
from .phrasing06 import clean
from .scope06s import Classroom as Scope, _active
from .social_learning import SELF_THRESHOLD

FORMAT = "PT06T-1"


def grounding(tasks):
    """Only the old teaching and practice facts can establish language."""
    bank = Links()
    for task in tasks:
        for row in task["teach"] + task["practice"]:
            bank = bank.revise(parse(row["fact"]))
    return bank


class _Teacher(Inquiry):
    """Require independent support for each different surface, even close variants."""

    def _observe(self, first, cmd):
        if first is not None:
            second = Observation.from_turn(cmd)
            a, b = (_unique(self.model, obs) for obs in (first, second))
            if a and b and a[1].shape != b[1].shape:
                return self._no_pair(first, second)
        return super()._observe(first, cmd)


def _lesson(bank, turns):
    """Replay only observations. No commands or caller-provided grammar."""
    require(1 <= len(turns) <= 4, "bounded lesson")
    chat = _Teacher(bank)
    for line in turns:
        observation = Observation.from_turn(line)
        if not observation.answer or not _unique(bank, observation):
            raise Refused("Bitte eine eindeutige Frage mit einer bereits belegten Antwort zeigen.")
        require(chat._proposal is None, "confirmation expected")
        response = chat.reply(line)
        if not (chat._proposal or chat._observation or chat._inquiry):
            raise Refused("Die Belege passen nicht zusammen. Bitte die Beobachtungen neu beginnen.")
    if not chat._proposal:
        return response, ()
    forms = chat._proposal[0].forms
    require(len(turns) == 2 * len(forms), "two supports per form")
    return response, forms


def _overlap(a, b):
    # A conservative test. Even a potential collision at different slot
    # positions is refused instead of changing an old surface's meaning.
    return len(a) == len(b) and all(x == y or "*" in (x, y) for x, y in zip(a, b))


def _form(item):
    return Form("ask", item["kind"], tuple(item["pattern"]))


class Classroom(Scope):
    format_tag = FORMAT

    def __init__(self, pop, sensor, session, references, controls=(), *, review="both"):
        require(type(references) is Links and review == "both", "PT06T needs two controls")
        self.references = references
        super().__init__(pop, sensor, session, controls, review=review)

    def _schedule(self):
        return pin([self.format_tag, super()._schedule(), sha256(self.references.dumps()).hexdigest()])

    def _append(self, number, previous, item):
        if not number:
            item["transfer"] = self.format_tag
        super()._append(number, previous, item)

    @staticmethod
    def _describe(number, item):
        if item["type"] == "language":
            return f"Ereignis {number} betrifft die Sprachform „{render(_form(item))}“."
        return Scope._describe(number, item)

    @staticmethod
    def _forms(events):
        return [_form(item) for item in _active(events).values() if item["type"] == "language"]

    def _anchor(self, form):
        candidates = [(owner, anchor) for owner, peer in self.pop.cores.items()
                      for anchor in peer._profile.grammar.forms
                      if anchor.action == "ask" and anchor.kind == form.kind
                      and anchor.shape in self.sensor.patterns]
        if len(candidates) != 1:
            raise Refused("Für diese Bedeutung fehlt eine eindeutige bekannte Frageform.")
        owner, anchor = candidates[0]
        return owner, anchor, self.sensor.patterns.index(anchor.shape)

    def _render(self, text, form):
        words = tokens(text)
        q = form.match(words)
        require(q and all(words.count(w.lower()) == 1 for w in (q.world, q.key)),
                "ambiguous slots")
        for peer in self.pop.cores.values():
            reading = understand(peer._profile.grammar, text)
            if reading.source == "ambiguous" or reading.result not in (None, q):
                raise Refused("Die Form widerspricht einer vorhandenen Lesart.")
        owner, anchor, pos = self._anchor(form)
        fill = {"@world": q.world, "@key": q.key}
        line = " ".join(fill.get(word, word) for word in anchor.pattern)
        projected = tokens(line)
        require(all(projected.count(v.lower()) == 1 for v in fill.values()), "repeated filler")
        require(float(self.pop._head(self.session, owner, "")[0][pos]) > SELF_THRESHOLD and
                super().identify(line) == (pos, q) and
                understand(self.pop.cores[owner]._profile.grammar, line).result == q,
                "lossy projection")
        return line, pos

    def _surface(self, text):
        if not self.sensor.impulse(text)[-1]:
            return text
        events, _ = self._load()
        words = tokens(text)
        forms = [f for f in self._forms(events) if f.match(words)]
        if len(forms) != 1:
            raise Refused("Welche Bedeutung hat die Frage? Bitte zwei eindeutige Beobachtungen zeigen.")
        return self._render(text, forms[0])[0]

    def identify(self, text):
        return super().identify(self._surface(text))

    def _validate(self, events, forms, turns):
        active = self._forms(events)
        require(len(active) + len(forms) <= MAX_FORMS, "language capacity")
        occupied = list(self.sensor.patterns) + [f.shape for f in active]
        rows = []
        for form in forms:
            if any(_overlap(form.shape, shape) for shape in occupied):
                raise Refused("Die neue Form könnte eine bekannte Frage überdecken.")
            occupied.append(form.shape)
            support = []
            for line in turns:
                obs = Observation.from_turn(line)
                q, learned = _unique(self.references, obs)
                if learned == form:
                    require(form.match(tokens(obs.text)) == q, "role mismatch")
                    base, pos = self._render(obs.text, form)
                    support.append([line, base])
            require(len(support) == 2, "independent examples required")
            rows.append(dict(type="language", pos=pos, kind=form.kind,
                             pattern=list(form.pattern), support=support))
        return rows

    def preview_language(self, turns, version):
        events, current = self._load()
        require(current == version, "stale proposal")
        message, forms = _lesson(self.references, turns)
        if forms:
            self._validate(events, forms, turns)
        return message, bool(forms)

    def confirm_language(self, turns, version):
        """One atomic approval, independently retractable entries."""
        require(not self.db.in_transaction, "another transaction is active")
        self.db.execute("BEGIN IMMEDIATE")
        try:
            events, current = self._load()
            require(current == version, "stale proposal")
            _, forms = _lesson(self.references, turns)
            require(forms, "incomplete proposal")
            rows = self._validate(events, forms, turns)
            ids = []
            for n, item in enumerate(rows, len(events) + 1):
                self._append(n, self._tip()[1], item)
                ids.append(n)
            self.db.commit()
            return ids
        except BaseException:
            self.db.rollback()
            raise


class Dialog(Corrections):
    def _reset(self):
        super()._reset()
        self.turns = ()

    def reply(self, line):
        try:
            command = clean(line)
            if command in ("nein", "abbruch"):
                return super().reply(line)
            if self.state == "start" and command.startswith("beobachtung mit antwort "):
                self.version = self.engine.version()
                self.state = "language"
            if self.state not in ("language", "approve_language"):
                return super().reply(line)
            if self.engine.version() != self.version:
                raise Refused("Der Stand hat sich geändert. Bitte neu beginnen.")
            if self.state == "approve_language":
                if command != "ja":
                    raise Refused("Sprachvorschlag verworfen.")
                ids = self.engine.confirm_language(self.turns, self.version)
                self._reset()
                if len(ids) == 1:
                    return f"Sprachform bestätigt. Ereignis {ids[0]}."
                return f"Sprachformen bestätigt. Ereignisse {ids[0]} und {ids[1]}."
            self.turns += (line,)
            message, ready = self.engine.preview_language(self.turns, self.version)
            if ready:
                self.state = "approve_language"
            return message
        except Refused as exc:
            self._reset()
            return str(exc) + " Keine Änderung."
        except ValueError:
            self._reset()
            return "Ungültige Eingabe. Vorgang verworfen."
