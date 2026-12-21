"""Pay only for executed private updates. Compare frozen pre/post states on later data."""
from lesson11i import initial, update, predict, review, execute, ledger11i, ROLES
from lesson11j import batch, label, LAG
from trial_rates07 import rng
from vibeweights.funding11j import choose, optional
from vibeweights.school10 import require, digest

VERSION = "pt11j6-v1"
OPTIONAL = "pt11j7-v1"
OPEN_MODES = ("open", "cautious", "always", "flex", "base", "adaptive")
SETTINGS = ("stable", "xor", "turn", "return")
MODES = ("adaptive", "fixed", "random", "flex", "repeat", "grow", "base", "always")
QUOTA = {"R": 8, "G": 8, None: 16}


def plan(mode, seed, o, n, surprise, history, remaining):
    if mode in ("open", "cautious"):
        return optional(surprise, history, ("R", "G"), explore=mode == "open")
    if mode == "adaptive":
        return choose(surprise, history, remaining)
    if mode == "random":
        actions = [k for k, count in QUOTA.items() for _ in range(count)]
        rng(VERSION, "schedule", seed, o).shuffle(actions)
        return actions[n-1]
    if mode == "base" or (mode != "always" and n % 2):
        return None
    if mode in ("flex", "always"):
        return choose(surprise, history, {"R": 1, "G": 1, None: 0})
    if mode == "fixed":
        return "R" if n % 4 else "G"
    return {"repeat": "R", "grow": "G"}[mode]


def train(base, state, paid):
    return state[0], update(base, state[1], paid), state[2]


def gain(base, before, after, xs, ys):
    def score(head):
        return review.assess(predict(base, head[1:], xs), ys)
    return score(before)-score(after)


def seal(base, token, events, states, baseline):
    archive = [{**s, **{"pre-"+o: b[o] for o in ROLES}} for s, b in zip(states, baseline, strict=True)]
    proof = [{**e, **{"pre-"+o: {} for o in ROLES}} for e in events]
    return ledger11i.seal(base, token, proof, archive)


def restore(base, token, saved):
    log, frames = ledger11i.restore(base, token, 12, *saved)
    def read(items, prefix=""):
        return [{o: row[prefix+o] for o in ROLES} for row in items]
    return read(log), read(frames), read(frames, "pre-")


def record(history, remaining, mode, e):
    if mode == "adaptive":
        remaining[e["action"]] -= 1
        require(remaining[e["action"]] >= 0, "overspent quota")
    history.append([e["surprise"], e["action"], e["gain"], None])
    if len(history) > LAG:
        history[-1-LAG][3] = e["later"]


def course(base, seed, origin, mode, rows, confirm, *, resume=None, withdraw=None, version=VERSION):
    require(((version == VERSION and mode in MODES) or
             (version == OPTIONAL and mode in OPEN_MODES)) and len(rows) == sum(QUOTA.values()), "invalid funding plan")
    if withdraw is not None:
        case, at = withdraw
        require(mode == ("adaptive" if version == VERSION else "open") and case in ("exercise", "immediate", "delayed")
                and type(at) is int and 12 < at <= len(rows), "wrong withdrawal")
    token = digest([version, seed, origin, rows, mode, list(QUOTA.items()), LAG])
    checkpoint = resume
    if resume is None:
        start = {o: (o, pair, ()) for o, pair in initial(base, seed).items()}
        events, states, baseline = [], [start], [start]
    else:
        events, states, baseline = restore(base, token, resume)
    histories = {o: [] for o in ROLES}
    quotas = {o: QUOTA.copy() for o in ROLES}
    for e in events:
        for o in ROLES:
            record(histories[o], quotas[o], mode, e[o])
    for n in range(len(events)+1, len(rows)+1):
        pre, post, event = {}, {}, {}
        for o in ROLES:
            remove = withdraw[0] if withdraw and o == "a" and n == withdraw[1] else None
            xs, _, now, late, flip = rows[n-1][o]
            require(flip is None, "unexpected noise")
            def answer(x):
                return label(confirm, n, o, x)
            labels = [None if remove == "exercise" and i == 0 else answer(x) for i, x in enumerate(xs)]
            paid = batch(xs, labels)
            current = states[-1][o]
            surprise = review.assess(predict(base, current[1:], xs), labels)
            pre[o] = train(base, current, paid)
            action = plan(mode, seed, o, n, surprise, histories[o], quotas[o])
            if action == "R":
                post[o] = train(base, pre[o], paid)
            elif action == "G":
                post[o] = execute(base, pre[o], paid, "W")
            else:
                require(action is None, "unknown operation")
                post[o] = pre[o]
            first = [None]*2 if remove == "immediate" else list(map(answer, now))
            later = [None]*2 if remove == "delayed" else list(map(answer, late))
            immediate = delayed = None
            if action and None not in first:
                immediate = gain(base, pre[o], post[o], now, first)
            if n > LAG and events[n-LAG-1][o]["action"] and None not in later:
                delayed = gain(base, baseline[n-LAG][o], states[n-LAG][o], late, later)
            event[o] = dict(labels=labels, now=first, late=later, surprise=surprise,
                            action=action, gain=immediate, later=delayed)
            record(histories[o], quotas[o], mode, event[o])
        events.append(event)
        states.append(post)
        baseline.append(pre)
        if n == 12:
            checkpoint = seal(base, token, events, states, baseline)
    if mode == "adaptive":
        require(not any(sum(q.values()) for q in quotas.values()), "unspent quota")
    return dict(events=events, states=states, baseline=baseline, token=token,
                checkpoint=checkpoint, saved=seal(base, token, events, states, baseline))
