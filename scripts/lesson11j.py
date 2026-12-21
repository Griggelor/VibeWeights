"""One private bank per head. Strategies share training, never their decision histories."""
from lesson11i import (initial, predict, scene, review, ROLES, compose11i, execute, update,
                       truth as previous_truth, ledger11i)
from trial_joint11d import reserve
from trial_rates07 import rng
from vibeweights import strategy11j as strategy
from vibeweights.school10 import require, digest
from work11j import cost

VERSION = "pt11j-v1"
SETTINGS = ("stable", "return", "xor", "turn", "noise")
MODES = ("adaptive", "short", "greedy", "narrow", "middle", "broad", "random", "full")
NAMES = ("once", "twice", "narrow", "wide", "fresh", "chain")
WIDTHS = (2, 3, 6)
FIXED = {"narrow": 2, "middle": 3, "broad": 6, "full": 6}
CASES = ("exercise", "immediate", "delayed")
LAG = 4


def truth(setting, n, o, x):
    if setting == "turn":
        setting = "stable" if n <= 16 else "xor"
    return previous_truth(setting, n, o, x)


def material(seed, setting, inventory, version=VERSION, rounds=32):
    require(setting in SETTINGS and type(rounds) is int and rounds > 0, "unknown course")
    streams = [(rng(version, key, seed), count) for key, count in
               (("teach", 4), ("probe", 12), ("now", 2), ("late", 2))]
    noise = rng(version, "noise", seed)
    rows, seen = [], inventory.copy()
    for n in range(1, rounds+1):
        row = {}
        for o in ROLES:
            blocks = [[scene.draw(r) for _ in range(k)] for r, k in streams]
            for block in blocks:
                for x in block:
                    reserve(seen, x)
            flip = noise.randrange(4) if setting == "noise" and 13 <= n <= 22 else None
            row[o] = (*blocks, flip)
        rows.append(row)
    return rows, seen


def label(confirm, n, o, x):
    y = confirm(n, o, x)
    require(type(y) is int and y in (0, 1), "missing or invalid label")
    return y


def batch(xs, ys):
    return [(x, y) for x, y in zip(xs, ys, strict=True) if y is not None]


def advance(base, origin, bank, paid, recent, program):
    def learn(k, state, examples):
        return k, update(base, state[1], examples), ()
    return {"once": learn("once", bank["once"], paid),
            "twice": learn("twice", bank["twice"], paid*2),
            "narrow": execute(base, bank["narrow"], paid, "G"),
            "wide": execute(base, bank["wide"], paid, "W"),
            "fresh": learn("fresh", origin["fresh"], recent*2),
            "chain": execute(base, bank["chain"], paid, program)}


def gains(frame):
    errors, code = frame["immediate"], frame["program"]
    if not errors:
        return {}
    result = {(k,): errors["once"]-errors[route]
              for k, route in zip("LGW", ("twice", "narrow", "wide"), strict=True)}
    if len(code) > 1:
        result[tuple(code)] = errors["once"]-errors["chain"]
    return result


class History:
    """Expose the winner's check for width and the best two for route ranking."""
    def __init__(self):
        self.widths, self.routes = [], []

    def observe(self, event, frame):
        top = sorted(event["order"], key=lambda k: round(event["loss"][k], 12))[:2]
        self.routes.append({k: [frame["immediate"].get(k), None] for k in top})
        # The winner's pair is also the only feedback attributable to that width.
        self.widths.append([len(event["order"]), *self.routes[-1][event["pick"]]])
        if frame["delayed"]:
            index = -1-LAG
            for k, pair in self.routes[index].items():
                pair[1] = frame["delayed"][k]
            winner = next(iter(self.routes[index]))
            self.widths[index][2] = frame["delayed"][winner]

    def fund(self, mode, seed, n, o):
        flags = dict(explore=mode != "greedy", delay=mode != "short")
        if mode in FIXED:
            width = FIXED[mode]
        elif mode == "random":
            width = rng(VERSION, "random", seed, n, o).choice(WIDTHS)
        else:
            width = strategy.allocate(WIDTHS, self.widths, **flags)
        return strategy.shortlist(NAMES, self.routes, width, **flags)


def choose(order, forecasts, answers, allowance):
    require(allowance % len(order) == 0 and 0 < allowance <= len(order)*len(answers),
            "unfunded comparison")
    size = allowance//len(order)
    loss = {k: review.assess(forecasts[k][:size], answers[:size]) for k in order}
    return dict(order=list(order), loss=loss, pick=min(order, key=lambda k: round(loss[k], 12)))


def seal(base, token, frames, states, log):
    """Seal every dormant trajectory plus the single adaptive decision history."""
    timeline = [{o+"/"+k: s[o][k] for o in ROLES for k in NAMES} for s in states]
    records = [{o+"/"+k: (dict(frame=f[o], event=e[o]) if k == NAMES[0] else {})
                for o in ROLES for k in NAMES} for f, e in zip(frames, log, strict=True)]
    return ledger11i.seal(base, token, records, timeline)


def restore(base, token, checkpoint):
    records, timeline = ledger11i.restore(base, token, 16, *checkpoint)
    require(set(timeline[0]) == {o+"/"+k for o in ROLES for k in NAMES}, "incomplete bank")
    states = [{o: {k: s[o+"/"+k] for k in NAMES} for o in ROLES} for s in timeline]
    def field(key):
        return [{o: t[o+"/"+NAMES[0]][key] for o in ROLES} for t in records]
    return field("frame"), states, field("event")


def course(base, seed, origin, rows, confirm, *, modes=MODES, withdraw=None, resume=None):
    require(modes and modes[0] == "adaptive" and set(modes) <= set(MODES)
            and len(set(modes)) == len(modes), "bad comparisons")
    require((resume is None or modes == ("adaptive",) and len(rows) >= 16) and
            (withdraw is None or withdraw in CASES and len(rows) >= 18), "bad intervention")
    token = digest([VERSION, seed, origin, rows, LAG, WIDTHS, NAMES])
    events = {m: [] for m in modes}
    checkpoint = resume
    if resume is None:
        frames = []
        states = [{o: {k: (k, pair, ()) for k in NAMES} for o, pair in initial(base, seed).items()}]
    else:
        frames, states, events["adaptive"] = restore(base, token, resume)
    memories = {m: {o: History() for o in ROLES} for m in modes}
    for i, frame in enumerate(frames):
        for o in ROLES:
            memories["adaptive"][o].observe(events["adaptive"][i][o], frame[o])

    for n in range(len(frames)+1, len(rows)+1):
        group = rows[n-1]
        frame, next_state = {}, {}
        picks = {m: {} for m in modes}
        for o in ROLES:
            remove = withdraw if n == 18 and o == "a" else None
            xs, probes, now, late, flip = group[o]
            def answer(x):
                return label(confirm, n, o, x)
            labels = [None if remove == "exercise" and i == 0 else answer(x) ^ (i == flip)
                      for i, x in enumerate(xs)]
            paid = batch(xs, labels)
            recent = [item for i in range(max(0, n-4), n-1)
                      for item in batch(rows[i][o][0], frames[i][o]["labels"])] + paid
            past = [gains(f[o]) for f in frames]
            code = "".join(compose11i.propose(tuple("LGW"), past, 4) or ("L",))
            bank = advance(base, states[0][o], states[-1][o], paid, recent, code)
            next_state[o] = bank
            # Fund every strategy before requesting the current control answers.
            orders = {m: memories[m][o].fund(m, seed, n, o) for m in modes}
            forecasts = {k: predict(base, s[1:], probes) for k, s in bank.items()}
            tests = list(map(answer, probes))
            for m, order in orders.items():
                picks[m][o] = choose(order, forecasts, tests, 72 if m == "full" else 24)

            def assess(snapshot, points, answers):
                return {k: review.assess(predict(base, s[1:], points), answers)
                        for k, s in snapshot.items()}
            first = [None]*2 if remove == "immediate" else list(map(answer, now))
            later = [None]*2 if remove == "delayed" else list(map(answer, late))
            frame[o] = dict(labels=labels, probe=tests, now=first, late=later, program=code,
                            immediate={} if None in first else assess(bank, now, first),
                            delayed={} if n <= LAG or None in later else
                            assess(states[n-LAG][o], late, later),
                            work=cost(states[-1][o], bank, code, len(paid), len(recent)))
            for m in modes:
                memories[m][o].observe(picks[m][o], frame[o])
        states.append(next_state)
        frames.append(frame)
        for m in modes:
            events[m].append(picks[m])
        if n == 16:
            checkpoint = seal(base, token, frames, states, events["adaptive"])
    return dict(frames=frames, states=states, events=events, token=token, checkpoint=checkpoint,
                saved=seal(base, token, frames, states, events["adaptive"]))
