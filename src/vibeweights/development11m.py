"""Private, replayable German lessons. The teacher and exam stay outside the learner.

One trusted writer owns the live receipt. A digest detects substitution relative
to that receipt, it is not authentication against a malicious teacher or host.
"""
from __future__ import annotations

from copy import deepcopy
import json
from math import fsum, isfinite, tanh

from .discovery11m import Discovery
from .meaning11m import Lexicon, parse_question
from .method11m import Learner
from .school10 import digest, encode, require
from .trust11l import estimate

VERSION = "pt11m-v1"
ACTIONS = ("a1", "a2", "b1", "b2", "skip1", "skip2")
ARMS = ("long", "short", "fixed", "linear", "blind")


EXTRA = ("compose", "single", "deep", "flat")


class Population:
    """Copy only immutable input weights. No writable reference to the host model."""

    def __init__(self, base, mode):
        require(mode in ARMS + EXTRA, "unknown arm")
        self.base = digest(base)
        self.mode = mode
        self._source = encode(base)
        self._projection = tuple(tuple(w) for w in base["shared"])
        require(self.projection and all(len(w) == 4 and all(isfinite(x) for x in w)
                                        for w in self.projection), "invalid shared input")
        self.words = Lexicon()
        self.heads = [Learner(grow=mode != "linear") for _ in range(2)]
        self.reused = [0, 0]
        depth = mode if mode in ("deep", "flat") else None
        self.discovery = ([Discovery(mode != "single", depth=depth) for _ in self.heads]
                          if mode in EXTRA else [])
        self.active = [{0}, {0}]

    @property
    def projection(self):
        return self._projection

    def protected(self):
        original = json.loads(self._source)
        require(digest(original) == self.base and
                self.projection == tuple(tuple(w) for w in original["shared"]), "changed projection")
        return original

    def retained(self, subject, signals):
        """Read a pre-school head using the same immutable input as the new learners."""
        from math import exp
        saved = self.protected()
        require(subject in saved["heads"], "unknown prior subject")
        weights = saved["heads"][subject]
        def decide(x):
            hidden = [tanh(sum(a*b for a, b in zip(row, x, strict=True))) for row in self.projection]
            z = sum(a*b for a, b in zip(weights[:-1], hidden, strict=True)) + weights[-1]
            return int(1/(1+exp(-max(-40., min(40., z)))) >= .5)
        return [decide(x) for x in signals]

    def state(self):
        self.protected()
        state = dict(base=self.base, mode=self.mode, words=self.words.state(),
                    heads=[h.state() for h in self.heads], reused=self.reused[:],
                    active=[sorted(s) for s in self.active])

        if self.discovery:
            state["discovery"] = deepcopy([d.state() for d in self.discovery])
        return state

    def features(self, text):
        parsed = parse_question(text)
        require(parsed is not None, "invalid classroom question")
        domain, a, b, steps = parsed
        # The host supplies syntax. Only the lexicon can supply event effects.
        # Neither the exact final quantities nor the predicates are inputs.
        x = {"balance": (a-b)/6, "domain:"+domain: 1.}
        u = v = 0
        for i, (word, n) in enumerate(steps):
            key = "word:"+word
            x[key] = x.get(key, 0.) + n/3
            if self.mode != "blind":
                change = self.words.signature(word)
                if change is None:
                    return None
                da, db = change
                u += da*n
                v += db*n
                x[f"a:{i}"], x[f"b:{i}"] = da*n/3, db*n/3
        if self.mode != "blind":
            x.update(da=u/4, db=v/4)
        signal = (tanh((a-b)/6), tanh(u/4), tanh(v/4), 1.)
        for k, row in enumerate(self.projection):
            x[f"core:{k}"] = tanh(sum(q*w for q, w in zip(signal, row, strict=True)))
        return x

    def inputs(self, text):
        x = self.features(text)
        if x is None:
            return None
        # Simultaneous one-hop cooperation. Neither learner sees the other label.
        a, b = [h.predict(x) for h in self.heads]
        return [{**x, "peer": 2*b-1}, {**x, "peer": 2*a-1}]

    def forecast(self, text):
        pair = self.inputs(text)
        if pair is None:
            return None
        neural = [h.predict(x) for h, x in zip(self.heads, pair, strict=True)]
        if self.discovery:
            return [d.predict(x, p) for d, x, p in zip(self.discovery, pair, neural, strict=True)]
        return neural

    def teach(self, text, labels, passes):
        require(type(labels) is list and len(labels) == 2 and
                all(type(y) is int and y in (0, 1) for y in labels), "invalid teacher")
        for _ in range(passes):
            pair = self.inputs(text)
            if pair is None:
                return
            for i, (h, x, y) in enumerate(zip(self.heads, pair, labels, strict=True)):
                prior = h.stats()["selected"]
                if self.discovery:
                    self.discovery[i].observe(x, y, h.predict(x))
                h.learn(x, y)
                now = h.stats()["selected"]
                self.reused[i] += int(now != prior and now in self.active[i])
                self.active[i].add(now)


def choose(mode, history, available=ACTIONS):
    if mode == "fixed" or mode in EXTRA:
        return "a1" if "a1" in available else "skip1"
    key = "later" if mode == "long" else "first"
    losses = estimate((0.,), [((0.,), item[key]) for item in history], local=False)
    return min(available, key=lambda a: round(losses.get(a, 0.), 12))


def follow(start, action, block):
    """Fork before opening either optional answer. Score each future item before training."""
    pupil = deepcopy(start)
    passes = int(action[-1])
    if not action.startswith("skip"):
        pupil.teach(*block["offers"][action[0]], passes)
    errors = []
    for text, labels in block["rows"]:
        pair = pupil.forecast(text)
        if pair is None:
            pair = (.5, .5)  # uncertainty charge on an unsupported prior
        errors.append(fsum((p-y)**2 for p, y in zip(pair, labels, strict=True))/2)
        pupil.teach(text, labels, passes)
    return pupil, errors[0], fsum(errors)/len(errors)


class Course:
    """Teacher-authorized event stream. Normal commits are atomic in memory."""

    def __init__(self, base, school, mode="long"):
        require(type(school) is str and school.strip(), "missing school identity")
        self.school = school
        self.pupil = Population(base, mode)
        self._events = []
        self._history = []
        self._stamp = self._seal()

    def _seal(self):
        return digest([VERSION, self.school, self.pupil.state(), self._events, self._history])

    @property
    def receipt(self):
        return self._stamp

    @property
    def history(self):
        return deepcopy(self._history)

    @property
    def sources(self):
        return frozenset(block["source"] for block, _ in self._events)

    def commit(self, block, *, parent, approved, forced=None):
        require(self._seal() == parent == self.receipt and digest(block) == approved,
                "stale or unapproved lesson")
        mode = self.pupil.mode
        require(set(block) == {"source", "facts", "offers", "rows"} and
                type(block["source"]) is str and block["source"].strip() and
                block["source"] not in self.sources and type(block["facts"]) is list and
                type(block["offers"]) is dict and set(block["offers"]) <= {"a", "b"} and type(block["rows"]) is list and
                block["rows"], "invalid or repeated lesson")
        start = deepcopy(self.pupil)
        for item in block["facts"]:
            require(start.words.observe(item), "invalid evidence")
        controlled = mode in ("linear", "blind")
        options = tuple(a for a in ACTIONS if a.startswith("skip") or a[0] in block["offers"])
        require(forced in options if controlled else forced is None, "invalid control")
        action = forced if controlled else choose(mode, self._history, options)
        first, later = {}, {}
        work = 0
        for option in ((action,) if controlled or mode in EXTRA else options):
            candidate, early, late = follow(start, option, block)
            work += sum(h.stats()["examples"]-p.stats()["examples"]
                        for h, p in zip(candidate.heads, start.heads, strict=True))
            if not controlled and mode not in EXTRA:
                first[option], later[option] = early, late
            if option == action:
                future = candidate
        record = dict(choice=action, first=first, later=later, work=work,
                      retained=sum(h.stats()["examples"]-p.stats()["examples"]
                                   for h, p in zip(future.heads, start.heads, strict=True)),
                      extra=int(not action.startswith("skip")),
                      exposed=(len(block["offers"]) if not controlled and mode not in EXTRA else int(not action.startswith("skip"))),
                      tasks=len(block["rows"]), stream=digest(block["rows"]),
                      stats=[h.stats() for h in future.heads], reused=future.reused[:],
                      state=digest(future.state()))
        self._events.append([deepcopy(block), forced])
        self._history.append(record)
        self.pupil = future
        self._stamp = self._seal()
        return self.receipt

    def save(self):
        require(self._seal() == self.receipt, "unrecorded state")
        return encode([VERSION, self.school, self.pupil.mode, self.pupil.base,
                       self._events, self._history, self.pupil.state()])

    @classmethod
    def restore(cls, base, school, mode, payload, expected):
        saved = json.loads(payload)
        require(type(saved) is list and len(saved) == 7 and
                saved[:4] == [VERSION, school, mode, digest(base)] and
                digest([VERSION, school, saved[6], saved[4], saved[5]]) == expected,
                "wrong school, core or receipt")
        result = cls(base, school, mode)
        for block, forced in saved[4]:
            result.commit(block, parent=result.receipt, approved=digest(block), forced=forced)
        require(result.save() == payload and result.receipt == expected, "replay mismatch")
        return result

    def withdraw(self, base, source, field, index, *, parent):
        """Rebuild from the approved prefix and remaining teaching, including branch choices."""
        require(self._seal() == parent == self.receipt and self.pupil.base == digest(base)
                and source in self.sources, "unauthorized revision")
        require((field in ("rows", "facts") and type(index) is int and index >= 0) or
                (field == "offers" and index in ("a", "b")), "invalid revocation")
        require(self.pupil.mode not in ("linear", "blind"), "rebuild controls from new choices")
        result = Course(base, self.school, self.pupil.mode)
        for block, _ in deepcopy(self._events):
            if block["source"] == source:
                require(index in block[field] if field == "offers" else index < len(block[field]),
                        "missing item")
                del block[field][index]
                if not block["rows"]:
                    continue  # revoke a block that no longer has a follow-up
            result.commit(block, parent=result.receipt, approved=digest(block))
        return result
