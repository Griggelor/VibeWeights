"""Private, restartable PT11N continuation. No access to exam generators or host writes."""
from copy import deepcopy
import json
from math import tanh

from .curriculum11n import features, words
from .discovery11n import Search
from .meaning11m import Lexicon
from .method11m import Learner
from .school10 import digest, encode, require

VERSION = "pt11n-v1"
ARMS = ("active", "linked", "subject", "mixed", "random", "flat", "blind")


def thaw(state):
    """Recreate a PT11M head from a host-verified state, preserving summation order."""
    obj = Learner(state["grow"])
    obj._features = set(state["features"])
    obj._units = state["units"]
    obj._methods = state["methods"]
    for method in obj._methods:
        table = method["unit_weights"]
        method["unit_weights"] = {k: table[k] for k in sorted(table, key=int)}
    obj._selected = state["selected"]
    obj._examples = state["examples"]
    obj._errors_since_growth = state["errors_since_growth"]
    obj._switches = state["switches"]
    return obj


class Pupil:
    def __init__(self, ancestor, identity, arm, facts):
        require(arm in ARMS and type(identity) is str and identity, "unknown continuation")
        ancestor.save()  # rejects drift before taking any copies
        self.parent = ancestor.receipt
        self.identity = identity
        self.arm = arm
        self._projection = ancestor.pupil.projection
        self._bound = digest([self.parent, self.identity, self.arm, self._projection])
        self.heads = deepcopy(ancestor.pupil.heads)
        self.methods = [Search("flat" if arm == "flat" else "deep") for _ in self.heads]
        self.facts = deepcopy(facts)
        self.refresh()
        self.timeline = []
        self.pending = []
        self.used = 0

    @property
    def projection(self):
        return self._projection

    def refresh(self):
        lex = Lexicon()
        for source, text in self.facts.items():
            require(source and lex.observe(text), "bad grounding")
        self.lexicon = lex
        self.meanings = {row["verb"]: row["signature"][0] for row in lex.state()["events"]
                         if row["signature"] in ([1, 0], [-1, 0])}

    def state(self):
        return dict(version=VERSION, parent=self.parent, identity=self.identity, arm=self.arm,
                    projection=self.projection, heads=[h.state() for h in self.heads],
                    methods=[s.state() for s in self.methods], facts=self.facts,
                    meanings=self.meanings, timeline=self.timeline, pending=self.pending, used=self.used)

    def save(self):
        require(digest([self.parent, self.identity, self.arm, self.projection]) == self._bound,
                "changed protected input")
        state = self.state()
        return encode(state), digest(state)

    def restore_extra(self, state):
        """Adapters may restore private histories before the canonical comparison."""

    @classmethod
    def restore(cls, ancestor, identity, arm, payload, expected):
        state = json.loads(payload)
        require(digest(state) == expected and state["version"] == VERSION and
                state["identity"] == identity and state["arm"] == arm and
                state["parent"] == ancestor.receipt, "foreign or stale receipt")
        obj = cls(ancestor, identity, arm, state["facts"])
        obj.heads = [thaw(h) for h in state["heads"]]
        obj.methods = [Search.restore(s) for s in state["methods"]]
        obj.timeline, obj.pending, obj.used = state["timeline"], state["pending"], state["used"]
        obj.restore_extra(state)
        require(obj.save() == (payload, expected), "unbound projection or evidence")
        return obj

    def represent(self, text, x):
        """Adapters may expose additional raw observations without replacing existing inputs."""
        return x

    def inputs(self, text):
        x = features(text, self.meanings)
        if x is None:
            return None
        if self.arm == "blind":
            x = {k: v for k, v in x.items() if not k.startswith("meaning_")}
        x = self.represent(text, x)
        signal = (x["number_0"], x["number_1"], x.get("meaning_0", 0.), 1.)
        for k, row in enumerate(self.projection):
            x[f"core:{k}"] = tanh(sum(a*b for a, b in zip(row, signal, strict=True)))
        p, q = (h.predict(x) for h in self.heads)
        return [{**x, "peer": 2*q-1}, {**x, "peer": 2*p-1}]

    def forecast(self, text):
        pair = self.inputs(text)
        if pair is None:
            return None
        neural = [h.predict(x) for h, x in zip(self.heads, pair, strict=True)]
        pred = [m.predict(x, p) for m, x, p in zip(self.methods, pair, neural, strict=True)]
        return pred, neural

    def teach(self, row):
        text, a, b = row
        require(words(text) and all(type(y) is int and y in (0, 1) for y in (a, b)), "bad lesson")
        pair = self.inputs(text)
        if pair is None:
            self.pending.append(row)
            return
        for h, m, x, y in zip(self.heads, self.methods, pair, (a, b), strict=True):
            m.observe(x, y, h.predict(x))
            h.learn(x, y)
        self.used += 1

    def resolve(self, source):
        require(source in self.facts, "missing contradiction")
        del self.facts[source]
        self.refresh()
        backlog, self.pending = self.pending, []
        for row in backlog:
            self.teach(row)

    def decide(self, texts):
        # The pupil sees the four texts and a known repeat. It has no answer callback.
        def uncertainty(text):
            pair = self.forecast(text)
            if pair is None:
                return -1.
            _, neural = pair
            return sum(p*(1-p) for p in neural)
        return max(range(len(texts)), key=lambda j: round(uncertainty(texts[j]), 12))


def advance(pupil, groups, conflict, *, forced=None, omit=None):
    """Run a phase on a private candidate. Caller commits only after validating it.

    A group consists of ten ordinary events and a teacher-owned answer panel.
    A revoked event is removed before either prediction or feedback.
    """
    require(not pupil.pending and len(groups) >= 9, "incomplete phase")
    yoked = pupil.arm in ("flat", "blind", "random")
    require((forced is not None) == yoked and (not yoked or len(forced) == len(groups)),
            "wrong teaching policy")
    require(omit is None or 0 <= omit < len(groups)*10 and omit % 10 != 9, "invalid revocation")
    choices, taught, delayed = [], [], 0
    source = f"conflict/{len(pupil.timeline)}"
    for j, (core, offers) in enumerate(groups):
        require(len(core) == 10 and len(offers) == 4, "incomplete lesson")
        if j == 4:
            require(source not in pupil.facts, "duplicate source")
            pupil.facts[source] = conflict
            pupil.refresh()
            require(pupil.forecast(core[0][0]) is None, "conflict failed to block")
        if j == 8:
            delayed = len(pupil.pending)
            pupil.resolve(source)
            require(not pupil.pending, "conflict unresolved")
        for i, row in enumerate(core):
            if 10*j+i != omit:
                pupil.teach(row)
                taught.append(row)
        panel = [core[-1], *offers]
        if yoked:
            choice = int(forced[j])
        elif pupil.arm == "active":
            choice = pupil.decide([row[0] for row in panel])
        else:
            choice = 0
        require(0 <= choice < len(panel), "invalid question")
        choices.append(str(choice))
        pupil.teach(panel[choice])
        taught.append(panel[choice])
    result = "".join(choices)
    require(not pupil.pending, "dangling dependencies")
    pupil.timeline.append(dict(choices=result, events=digest(taught), conflict=conflict,
                               deferred=delayed, omit=omit))
    return result
