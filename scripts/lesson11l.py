"""Private advice with delayed calibration, optional probes and growing rule sets."""
from collections import Counter
from math import fsum

from lesson11k import (Memory, material as basic, propose, label, batch, predict, initial,
                       scene, reserve, review, rng, ROLES, CASES, ledger11i, truth)
from lesson_criterion11k import Evaluator
from vibeweights import trust11l, invent11l
from vibeweights.school10 import digest, require

VERSION = "pt11l-v1"
ACTIVE = "pt11l5-v1"
INVENT = "pt11l6-v1"
SCALE = "pt11l7-v1"
MODES = {
    VERSION: ("trust", "flat", "forget", "off", "only", "accepted", "lock", "instant", "direct"),
    ACTIVE: ("active", "random", "none", "quiet"),
    SCALE: ("scale", "bounded", "trust", "direct"),
    INVENT: ("invent", "latest", "fixed", "alone"),
}


def cases(version):
    return (*CASES, "extra") if version == ACTIVE else CASES


def material(seed, setting, inventory, version, rounds=32):
    rows, seen = basic(seed, setting, inventory, version, rounds)
    stream = rng(version, "extra", seed)
    for group in rows:
        for o in ROLES:
            pool = [scene.draw(stream) for _ in range(12)] if version == ACTIVE else []
            for x in pool:
                reserve(seen, x)
            group[o] = (*group[o][:3], pool)
    return rows, seen


def questions(base, mode, candidates, pool):
    if not pool or mode == "none":
        return []
    if mode == "random":
        return [0, 1]
    predictions = {k: predict(base, s[1:], pool) for k, s in candidates.items()}
    if mode == "quiet":
        # Reverse the order of indices as well as variance to keep ties stable.
        reverse = {k: p[::-1] for k, p in predictions.items()}
        return [len(pool)-1-i for i in trust11l.query(reverse, len(pool))[-2:][::-1]]
    return trust11l.query(predictions, 2)


def best(scores):
    return min(scores, key=lambda k: round(scores[k], 12))


def project(x):
    error, fresh, surprise, phase, frequency, keep, recall = x
    return error, fresh, surprise*error, phase*fresh, frequency, keep, recall


class Head:
    def __init__(self, base, mode, version):
        self.base, self.mode, self.version = base, mode, version
        self.bank = Memory(base, None, expanding=True)
        self.scorer = Evaluator(base, "learned")
        self.counts, self.strikes, self.banned = Counter(), Counter(), set()
        self.pending, self.history, self.contrasts = [], [], []
        self.training, self.rules = [], {}

    def panel(self, states, o, menu, tests, labels):
        n = len(states)
        self.bank.add_panel(tests, labels)
        if n > 8:
            self.bank.detect(states[8][o], n)

        def measure(state):
            panels = self.bank.panels(state, self.bank.start-1)
            return (fsum(v for block in panels for v in block)/sum(map(len, panels)),
                    fsum(panels[-1])/len(panels[-1]))

        measured = {k: measure(s) for k, s in menu.items()}
        source = None
        if n > 1 and self.mode != "forget":
            old = [measure(s[o]) for s in states[:-1]]
            source = min(range(len(old)), key=lambda i: round(old[i][0], 12))
            menu["recall"] = states[source][o]
            measured["recall"] = old[source]
        return source, {k: v[0] for k, v in measured.items()}, {k: v[1] for k, v in measured.items()}

    def factor(self, context):
        if self.mode == "direct":
            return 0.
        if self.mode not in ("scale", "bounded"):
            return 1.
        value = trust11l.influence(context, self.contrasts)
        return min(1., max(0., value)) if self.mode == "bounded" else value

    def choose(self, loss, scores, features, context):
        advice = {"raw": best({k: v for k, v in loss.items() if k != "recall"})}
        if "recall" in loss:
            advice["memory"] = "recall"
        advice["judge"] = best(scores)
        for name, weights in self.rules.items():
            advice[name] = best({k: invent11l.score(weights, project(x)) for k, x in features.items()})
        corrections = trust11l.estimate(context, self.history)
        adjust = {m: corrections.get(m, 0.) for m in advice}
        factor = self.factor(context)
        ranks = {m: loss[k]+factor*adjust[m] for m, k in advice.items() if m not in self.banned}
        if self.mode == "flat" and "memory" in ranks:
            ranks["memory"] = loss["recall"]+adjust["raw"]
        if self.mode == "off":
            del ranks["judge"]
        if self.mode == "direct":
            ranks = {m: loss[k] for m, k in advice.items() if m != "judge"}
        if self.mode == "only":
            ranks = {"judge": ranks["judge"]}
        if self.mode in ("latest", "fixed"):
            last = next(reversed(self.rules), None) if self.mode == "latest" else None
            ranks = {m: v for m, v in ranks.items() if m not in self.rules or m == last}
        if self.mode == "alone":
            last = next(reversed(self.rules), "raw")
            ranks = {last: ranks[last]}
        return advice, adjust, best(ranks), factor

    def complete(self, source, outcome):
        context, features, advice, advisor, losses, adjust = source
        errors, version = {}, []
        if outcome:
            for k, x in features.items():
                self.scorer.judge.observe(x, outcome[k])
            errors = {m: outcome[k]-losses[k] for m, k in advice.items()
                      if self.mode != "accepted" or m == advisor}
            if self.version == INVENT:
                row = {k: project(x) for k, x in features.items()}
                self.training.append((row, outcome))
                weights = invent11l.fit(self.training, len(next(iter(row.values()))))
                self.rules[f"v{len(self.rules)+1}"] = weights
                version = list(weights)
        if self.mode == "lock":
            for m, k in advice.items():
                worse = outcome and round(outcome[k]-outcome[advice["raw"]], 12) > 0
                self.strikes[m] = self.strikes[m]+1 if worse else 0
                if self.strikes[m] >= 3:
                    self.banned.add(m)
        if self.version == SCALE:
            # Use predictions saved at the source, never refit them with future answers.
            pairs = [(adjust[m]-adjust["raw"], errors[m]-errors["raw"]) for m in errors if m != "raw"]
            self.contrasts.append((context, pairs))
        self.history.append((context, errors))
        return errors, version

    def observe(self, source, menu, audit, check):
        # Hold the original candidates fixed, including every rejected alternative.
        self.pending.append((source, menu, []))
        for _, frozen, pairs in self.pending:
            pairs.append({} if None in check else {
                k: review.assess(predict(self.base, s[1:], audit), check) for k, s in frozen.items()})
        test = self.pending[-1][-1][-1]
        duration = 1 if self.mode == "instant" else 3
        outcome, errors, version = {}, {}, []
        if len(self.pending) == duration:
            original, frozen, pairs = self.pending.pop(0)
            if all(pairs):
                outcome = {k: fsum(p[k] for p in pairs)/duration for k in frozen}
            errors, version = self.complete(original, outcome)
        return test, outcome, errors, version

    def step(self, seed, o, states, row, answer, remove):
        n = len(states)
        xs, tests, audit, pool = row
        labels = [None if remove == "exercise" and i == 0 else answer(x) for i, x in enumerate(xs)]
        current = states[-1][o]
        surprise = review.assess(predict(self.base, current[1:], xs), labels)
        menu = propose(self.base, self.version, self.mode, seed, n, o, current, batch(xs, labels))
        query = questions(self.base, self.mode, menu, pool)
        extra = [None if remove == "extra" and j == 0 else answer(pool[i]) for j, i in enumerate(query)]
        probe = [None if remove == "probe" and i == 0 else answer(x) for i, x in enumerate(tests)]
        source, loss, latest = self.panel(states, o, menu, tests+[pool[i] for i in query], probe+extra)
        phase = self.bank.phase
        features, scores = self.scorer.evaluate(loss, latest, surprise, phase, self.counts, n)
        context = (surprise, float(phase), loss["keep"], latest["keep"])
        advice, adjust, advisor, factor = self.choose(loss, scores, features, context)
        pick = advice[advisor]
        self.counts[pick] += 1
        future = menu[pick]
        # Independent check answers first become available after this choice.
        check = [None, None] if remove == "check" else list(map(answer, audit))
        record = context, features, advice, advisor, loss, adjust
        test, outcome, errors, version = self.observe(record, menu, audit, check)
        event = dict(labels=labels, probe=probe, query=query, extra=extra, check=check,
                     surprise=surprise, phase=phase, start=self.bank.start, source=source,
                     loss=loss, features={k: list(x) for k, x in features.items()}, scores=scores,
                     advice=advice, context=list(context), adjust=adjust, advisor=advisor, pick=pick,
                     test=test, outcome=outcome, errors=errors, centers=len(self.scorer.judge.units),
                     version=version)
        if self.version == SCALE:
            event["scale"] = factor
        return future, event

    def snapshot(self):
        return digest([self.scorer.judge.units, self.pending, self.history, self.training, self.contrasts,
                       self.rules, self.counts, self.strikes, sorted(self.banned),
                       self.bank.start, self.bank.phase, self.bank.bank])


def course(base, seed, setting, version, mode, rows, confirm, *, resume=None, withdraw=None):
    require(version in MODES and mode in MODES[version], "unavailable comparison")
    require(withdraw is None or withdraw in cases(version) and len(rows) >= 25, "invalid withdrawal")
    token = digest([version, seed, setting, mode, rows])
    heads = {o: Head(base, mode, version) for o in ROLES}
    events, states = [], [{o: (o, pair, ()) for o, pair in initial(base, seed).items()}]
    checkpoint = None
    if resume is not None:
        require(len(rows) >= 24, "short prefix")
        past, saved = ledger11i.restore(base, token, 24, *resume)
        require(saved[0] == states[0], "invalid initial state")
    for n, group in enumerate(rows, 1):
        future, log = {}, {}
        restoring = resume is not None and n <= 24
        for o, head in heads.items():
            row = group[o]
            if restoring:
                # Reconstruct pending reviews using only the recorded labels.
                item = past[n-1][o]
                xs, tests, audit, pool = row
                points = xs+tests+audit+[pool[i] for i in item["query"]]
                ys = item["labels"]+item["probe"]+item["check"]+item["extra"]
                known = dict(zip(points, ys, strict=True))
                def answer(x):
                    require(x in known, "unrecorded answer")
                    return known[x]
            else:
                def answer(x):
                    return label(confirm, n, o, x)
            remove = withdraw if n == 25 and o == "a" else None
            future[o], log[o] = head.step(seed, o, states, row, answer, remove)
        if restoring:
            require(log == past[n-1] and future == saved[n], "inconsistent prefix")
        events.append(log)
        states.append(future)
        if n == 24:
            checkpoint = ledger11i.seal(base, token, events, states)
            require(resume is None or checkpoint == resume, "changed prefix")
    return dict(token=token, events=events, states=states, checkpoint=checkpoint,
                private={o: head.snapshot() for o, head in heads.items()},
                saved=ledger11i.seal(base, token, events, states))
