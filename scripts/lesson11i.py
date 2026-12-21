"""Private choice and counterfactual feedback. The teacher lives outside the selector."""
from lesson11d import initial
from lesson_growth11h import predict, proposals, review, scene, ROLES
from trial_joint11d import reserve
from trial_partial11d import update
from trial_rates07 import rng
from vibeweights import aid11i, choice11i, compose11i, ledger11i
from vibeweights.school10 import digest, require

VERSION = "pt11i-v1"
EXTENDED = "pt11i7-v1"
SETTINGS = ("stable", "split", "return", "xor", "noise")
MODES = ("learned", "raw", "local", "discard", "plain", "practice",
         "no_learn", "no_recall", "no_grow", "no_spawn")
STEPS = {"L": "learn", "G": "grow", "W": "wide"}


def material(seed, setting, inventory, version=VERSION, rounds=32):
    require(setting in SETTINGS and type(rounds) is int and rounds > 0, "bad classroom")
    menu, probe, later, noise = (rng(version, key, seed) for key in ("menu", "probe", "later", "noise"))
    rows, seen = [], inventory.copy()
    for n in range(1, rounds+1):
        group = {}
        for o in ROLES:
            axis = {"a": 2, "b": 1}[o] if setting == "split" else None
            pool = [scene.draw(menu, axis) for _ in range(16)]
            tests = [scene.draw(probe) for _ in range(2)]
            held = [scene.draw(later) for _ in range(2)]
            for x in pool+tests+held:
                reserve(seen, x)
            flip = noise.randrange(5) if setting == "noise" and 13 <= n <= 22 else None
            group[o] = pool, tests, held, flip
        rows.append(group)
    return rows, seen


def truth(setting, n, o, x):
    require(setting in SETTINGS and o in ROLES and scene.feasible(x), "bad question")
    a, b, c, _ = x
    if setting == "xor":
        return int((a*b if o == "a" else b*c) > 0)
    if o == "b":
        return int(a+b-c > 0)
    return int(5*a-7*b+3*c > 0) ^ (setting == "return" and 17 <= n <= 24)


def supplement(token, n, o, group, mode):
    own = group[o][0]
    axis = None if mode == "local" else aid11i.request(own)
    if axis is None:
        return axis, own[4]
    sender = "b" if o == "a" else "a"
    route = token, n, sender, o, group[sender][0], axis
    return axis, aid11i.receive(*route, *aid11i.send(*route))


def practice(base, state, batch):
    name, pair, units = state
    return name, update(base, pair, batch*2), units


def extend(base, state, batch, width):
    _, grown = next(proposals(base, state[1:], batch, "forced", (width,)))
    return state[0], *grown


def execute(base, state, batch, program):
    """The host interprets data only. No dynamic code or changes to permissions."""
    actions = {"L": lambda s: practice(base, s, batch),
               "G": lambda s: extend(base, s, batch, .35),
               "W": lambda s: extend(base, s, batch, .8)}
    require(program and all(p in actions for p in program), "unfunded operation")
    for p in program:
        state = actions[p](state)
    return state


def options(base, version, seed, n, o, mode, states, batch, extra, bank, programs, budget):
    xs, ys = zip(*bank, strict=True)
    candidates, losses = {}, {}
    current = states[-1][o]
    source = radius = None

    def add(key, alternatives):
        def measured():
            for index, state in alternatives:
                value = review.assess(predict(base, state[1:], xs), ys)
                yield index, state, value
        index, candidates[key], losses[key] = min(measured(), key=lambda row: round(row[2], 12))
        return index

    if mode != "no_learn":
        add("learn", [(None, practice(base, current, batch))])
    if mode == "practice":
        return candidates, losses, source, radius
    if mode not in ("plain", "no_recall") and len(states) > 1:
        source = add("recall", ((i, s[o]) for i, s in enumerate(states[:-1])))
    if version == EXTENDED:
        for key, width in (("grow", .35), ("wide", .8)):
            add(key, [(None, extend(base, current, batch, width))])
    elif mode != "no_grow":
        radius = add("grow", ((k, (current[0], *s)) for k, s in
                              proposals(base, current[1:], batch, "forced")))
    if mode != "plain":
        if mode != "no_spawn":
            r = rng(version, "new", seed, n, o)
            pair = [r.uniform(-.3, .3) for _ in range(4)]+[0.], [0.]*4
            add("spawn", [(None, practice(base, (o+str(n), pair, ()), batch))])
        key, example = extra
        add(key, [(None, practice(base, current, batch+[example]))])
    add("wait", [(None, current)])
    if version == EXTENDED and mode != "fixed":
        randomizer = rng(version, "random", seed, n, o) if mode == "random" else None
        program = compose11i.propose(tuple(STEPS), programs, budget, randomizer)
        if program:
            add("combo:"+"".join(program), [(None, execute(base, current, batch, program))])
    return candidates, losses, source, radius


class Memory:
    """Derive all transient memory from a private transcript, including on resume."""
    def __init__(self):
        self.queue, self.bank, self.history, self.programs = [], [], [], []

    def window(self, tests, answers):
        self.bank = self.bank[-6:]+list(zip(tests, answers, strict=True))
        return self.bank

    def record(self, mode, event, paid):
        pick, check = event["pick"], event["check"]
        if pick == "wait":
            if mode != "discard":
                self.queue.extend(paid)
        elif pick != "recall":
            self.queue.clear()
        self.history.append({k: (event["loss"][k], check[k]) for k in check})
        gains = {}
        if "wide" in check:
            gains = {(p,): check["wait"]-check[k] for p, k in STEPS.items()}
            for k in check:
                if k.startswith("combo:"):
                    gains[tuple(k[6:])] = check["wait"]-check[k]
        self.programs.append(gains)


def exercises(pool, labels):
    return [(x, y) for x, y in zip(pool[:4], labels[:4], strict=True) if y is not None]


def course(base, seed, origin, mode, rows, confirm, *, version=VERSION, budget=4,
           resume=None, withdraw=None):
    require((version == VERSION and mode in MODES) or
            (version == EXTENDED and mode in ("learned", "fixed", "random")), "unknown lesson")
    require(withdraw is None or (mode == "learned" and len(rows) >= 18 and
            withdraw in ("exercise", "feedback")), "invalid intervention")
    token = digest([origin, version, seed, mode, budget, rows])
    memories = {o: Memory() for o in ROLES}
    checkpoint = resume
    if resume is None:
        events = []
        states = [{o: (o+"0", pair, ()) for o, pair in initial(base, seed).items()}]
    else:
        events, states = ledger11i.restore(base, token, 16, *resume)
        for group, event in zip(rows[:16], events, strict=True):
            for o, item in event.items():
                memories[o].window(group[o][1], item["probe"])
                memories[o].record(mode, item, exercises(group[o][0], item["labels"]))

    for n in range(len(events)+1, len(rows)+1):
        group, event, future = rows[n-1], {}, {}
        for o in ROLES:
            memory = memories[o]
            pool, tests, held, flip = group[o]
            axis, fifth = supplement(token, n, o, group, mode)
            remove = withdraw if n == 18 and o == "a" else None

            def answer(x):
                y = confirm(n, o, x)
                require(type(y) is int and y in (0, 1), "missing confirmation")
                return y

            labels = [None if remove == "exercise" and i == 0 else answer(x) ^ (i == flip)
                      for i, x in enumerate(pool[:4]+[fifth])]
            paid = exercises(pool, labels)
            extra = "peer" if axis is not None else "extra", (fifth, labels[4])
            probe = list(map(answer, tests))
            candidates, loss, source, radius = options(
                base, version, seed, n, o, mode, states, memory.queue+paid, extra,
                memory.window(tests, probe), memory.programs, budget)
            pick = choice11i.select(loss, memory.history, 0. if mode == "raw" else 1.)
            future[o] = candidates[pick]
            # Nothing above receives the held-out answers or the next round.
            later = [None, None] if remove == "feedback" else list(map(answer, held))
            check = {} if remove == "feedback" else {
                k: review.assess(predict(base, state[1:], held), later)
                for k, state in candidates.items()}
            event[o] = dict(labels=labels, probe=probe, later=later, axis=axis, pick=pick,
                            order=list(candidates), loss=loss, check=check, queued=len(memory.queue),
                            source=source, radius=radius)
            memory.record(mode, event[o], paid)
        events.append(event)
        states.append(future)
        if n == 16:
            checkpoint = ledger11i.seal(base, token, events, states)
    return dict(events=events, states=states, heads=states[-1], checkpoint=checkpoint,
                saved=ledger11i.seal(base, token, events, states), token=token)
