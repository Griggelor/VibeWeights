"""Private rolling decisions. The host supplies labels, never a regime indicator."""
from itertools import product
from math import fsum

from lesson11i import initial, predict, scene, review, ROLES, practice, extend, ledger11i
from lesson11j import batch, label
from trial_joint11d import reserve
from trial_rates07 import rng
from vibeweights import policy11k as policy
from vibeweights.school10 import require, digest

VERSION = "pt11k-v1"
OPEN = "pt11k7-v1"
OPEN_MODES = ("open", "priced", "capped", "eight", "all")
SETTINGS = ("stable", "temporary", "lasting", "turn", "noise")
MODES = ("adaptive", "one", "four", "eight", "plain", "bold", "blind", "forced", "forget")
SIZES = (1, 2, 4, 8)
BONUSES = (0., .025, .1)
GRID = tuple(product(SIZES, BONUSES))
FIXED = {"one": 1, "four": 4, "eight": 8}
CASES = ("exercise", "probe", "check")


def truth(setting, n, o, x):
    require(setting in SETTINGS and o in ROLES and scene.feasible(x), "bad question")
    a, b, c, _ = x
    if o == "b":
        return int(a+b-c > 0)
    if setting == "turn" and n >= 17:
        return int(a*b > 0)
    flipped = n >= 17 and (setting == "lasting" or setting == "temporary" and n <= 24)
    return int(5*a-7*b+3*c > 0) ^ flipped


def material(seed, setting, inventory, version=VERSION, rounds=32):
    require(setting in SETTINGS and type(rounds) is int and rounds > 0, "bad classroom")
    teach, probe, check, noise = (rng(version, key, seed) for key in ("teach", "probe", "check", "noise"))
    rows, seen = [], inventory.copy()
    for n in range(1, rounds+1):
        row = {}
        for o in ROLES:
            xs = [scene.draw(teach) for _ in range(4)]
            tests = [scene.draw(probe) for _ in range(4)]
            audit = [scene.draw(check) for _ in range(2)]
            for x in xs+tests+audit:
                reserve(seen, x)
            flip = noise.randrange(4) if setting == "noise" and 13 <= n <= 22 else None
            row[o] = xs, tests, audit, flip
        rows.append(row)
    return rows, seen


class Memory:
    def __init__(self, base, evaluator, expanding=False):
        self.expanding = expanding
        self.base, self.evaluator = base, evaluator
        self.bank, self.history, self.counts = [], [], {}
        self.phase, self.start = 0, 1
        self.cache = {}

    def add_panel(self, tests, probe):
        self.bank.append((tests, probe))
        # Keep only reusable predictions on this head's own control panels.
        if not self.expanding:
            self.cache.pop(len(self.bank)-max(SIZES), None)

    def plan(self, mode, n, surprise):
        if not self.expanding:
            sizes = (FIXED[mode],) if mode in FIXED else SIZES
            bonuses = {"plain": (0.,), "bold": (.1,)}.get(mode, BONUSES)
            return policy.plan(sizes, bonuses, self.history, surprise)
        sizes = tuple(range(1, n+1))
        allowed = {"eight": (min(8, n),), "all": (n,), "capped": sizes[:8]}.get(mode, sizes)
        # Longer lookbacks had exactly the same observations as the full prefix.
        history = [(s, {(h, b): checks[min(h, j), b] for h in allowed for b in BONUSES}
                    if checks else {}) for j, (s, checks) in enumerate(self.history, 1)]
        return policy.plan(allowed, BONUSES, history, surprise, price=.001 if mode == "priced" else 0.)

    def grid(self):
        return tuple(product(range(1, len(self.bank)+1), BONUSES)) if self.expanding else GRID

    def commit(self, event):
        feedback = event["feedback"]
        self.history.append((event["surprise"], dict(zip(self.grid(), feedback, strict=True)) if feedback else {}))
        self.phase, self.start = event["phase"], event["start"]
        name = event["pick"]
        self.counts[name] = self.counts.get(name, 0)+1

    def detect(self, reference, n):
        if n <= 8:
            return
        tests, labels = self.bank[-1]
        pairs = batch(predict(self.base, reference[1:], tests), labels)
        mismatch = sum((p >= .5) != y for p, y in pairs)/len(pairs)
        phase = 1 if mismatch >= .75 else 0 if mismatch <= .25 else self.phase
        if phase != self.phase:
            self.phase, self.start = phase, n

    def panels(self, state, first):
        key = (*map(tuple, state[1]), state[2])
        result = []
        for i in range(first, len(self.bank)):
            cache = self.cache.setdefault(i+1, {})
            if key not in cache:
                xs, ys = self.bank[i]
                cache[key] = [(p-y)**2 for p, y in batch(predict(self.base, state[1:], xs), ys)]
            result.append(cache[key])
        return result

    def compare(self, mode, n, choices, archive, surprise):
        available = n if mode == "blind" else n-self.start+1
        sizes = range(1, n+1) if self.expanding else SIZES
        start = n-min(max(sizes), available)
        active = {k: self.panels(v, start) for k, v in choices.items()}
        old = [self.panels(s, start) for s in archive]
        menus, winners = {}, []
        for h in sizes:
            if self.expanding and h > available:
                menus[h] = menus[available]
                winners.extend(winners[-len(BONUSES):])
                continue
            def error(series):
                values = [v for panel in series[-h:] for v in panel]
                return fsum(values)/len(values)
            losses = {k: error(v) for k, v in active.items()}
            latest = {k: fsum(v[-1])/len(v[-1]) for k, v in active.items()}
            options = choices.copy()
            source = None
            if old:
                measured = list(map(error, old))
                source = min(range(len(old)), key=lambda i: round(measured[i], 12))
                options["recall"] = archive[source]
                losses["recall"] = measured[source]
                latest["recall"] = fsum(old[source][-1])/len(old[source][-1])
            if self.evaluator:
                features, scores = self.evaluator.evaluate(losses, latest, surprise, self.phase, self.counts, n)
            else:
                features, scores = {}, losses
            menus[h] = options, losses, source, features, scores
            winners.extend(policy.rank(scores, self.counts, b) for b in BONUSES)
        return menus, winners


def propose(base, version, mode, seed, n, o, current, paid):
    choices = {} if mode == "forced" else {"keep": current}
    choices["learn"] = practice(base, current, paid)
    choices["grow"] = extend(base, current, paid, .35)
    r = rng(version, "new", seed, n, o)
    pair = [r.uniform(-.3, .3) for _ in range(4)]+[0.], [0.]*4
    choices["restart"] = practice(base, (o, pair, ()), paid)
    return choices


def step(base, seed, version, mode, n, o, states, memory, row, confirm, remove):
    xs, tests, audit, flip = row
    def answer(x):
        return label(confirm, n, o, x)
    labels = [None if remove == "exercise" and i == 0 else answer(x) ^ (i == flip)
              for i, x in enumerate(xs)]
    paid = batch(xs, labels)
    current = states[-1][o]
    surprise = review.assess(predict(base, current[1:], xs), labels)
    h, bonus = memory.plan(mode, n, surprise)
    evaluator = memory.evaluator
    if evaluator:
        delay = evaluator.duration(surprise)
    choices = propose(base, version, mode, seed, n, o, current, paid)
    archive = [] if mode == "forget" else [s[o] for s in states[:-1]]
    probe = [None if remove == "probe" and i == 0 else answer(x) for i, x in enumerate(tests)]
    memory.add_panel(tests, probe)
    if n > 8:
        memory.detect(states[8][o], n)
    menus, winners = memory.compare(mode, n, choices, archive, surprise)
    selected, losses, source, features, scores = menus[h]
    grid = memory.grid()
    pick = winners[grid.index((h, bonus))]
    future = selected[pick]
    # Only now open the independent check. A missing pair contributes no imputed score.
    check = [None, None] if remove == "check" else list(map(answer, audit))
    test, feedback = {}, []
    if None not in check:
        measured = {}
        def judge(state):
            key = id(state)
            if key not in measured:
                measured[key] = review.assess(predict(base, state[1:], audit), check)
            return measured[key]
        test = {k: judge(state) for k, state in selected.items()}
        feedback = [judge(menus[size][0][k]) for (size, _), k in zip(grid, winners, strict=True)]
    event = dict(labels=labels, probe=probe, check=check, surprise=surprise, phase=memory.phase,
                 start=memory.start, h=h, bonus=bonus, pick=pick, source=source, loss=losses,
                 test=test, winners=winners, feedback=feedback)
    if evaluator:
        event.update(evaluator.observe(delay, features, scores, selected, surprise, audit, check))
    memory.commit(event)
    return future, event


def course(base, seed, origin, mode, rows, confirm, *, version=VERSION, factory=None,
           resume=None, withdraw=None):
    if factory is None:
        require((version == VERSION and mode in MODES) or (version == OPEN and mode in OPEN_MODES), "bad comparison")
    else:
        require(factory.accept(version, mode), "bad evaluator")
    require(withdraw is None or withdraw in CASES and len(rows) >= 25, "bad withdrawal")
    token = digest([version, seed, origin, mode, rows, GRID])
    memories = {o: Memory(base, factory(base, mode) if factory else None, version == OPEN) for o in ROLES}
    checkpoint = resume
    if resume is None:
        events = []
        states = [{o: (o, pair, ()) for o, pair in initial(base, seed).items()}]
    else:
        require(len(rows) >= 24, "missing prefix")
        events, states = ledger11i.restore(base, token, 24, *resume)
        for i, e in enumerate(events):
            for o, memory in memories.items():
                memory.add_panel(rows[i][o][1], e[o]["probe"])
                if factory:
                    memory.evaluator.rebuild(seed, version, i+1, o, states, memory, rows[i][o], e[o])
                memory.commit(e[o])
    for n in range(len(events)+1, len(rows)+1):
        future, group = {}, {}
        for o in ROLES:
            remove = withdraw if n == 25 and o == "a" else None
            future[o], group[o] = step(base, seed, version, mode, n, o, states,
                                       memories[o], rows[n-1][o], confirm, remove)
        events.append(group)
        states.append(future)
        if n == 24:
            checkpoint = ledger11i.seal(base, token, events, states)
    judges = {o: m.evaluator.snapshot() for o, m in memories.items()} if factory else {}
    return dict(token=token, events=events, states=states, checkpoint=checkpoint, judges=judges,
                saved=ledger11i.seal(base, token, events, states))
