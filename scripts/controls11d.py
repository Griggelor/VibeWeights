"""PT11D controls. Two independent menus, one supervised label per selected item."""
import math

import exchange11d
from inquiry11c import validate
import trial_rates07 as net
from vibeweights.school10 import digest, require

OWNERS = ("a", "b")
MODES = ("full", "shared", "frozen", "linear", "linear_gated")


def _initial(base, heads, mode):
    require(mode in MODES and set(heads) == set(OWNERS), "invalid comparison")
    state = dict(mode=mode, heads={})
    for who, (head, offset) in heads.items():
        require(len(head) == 5 and len(offset) == 4 and
                all(type(v) in (int, float) and math.isfinite(v) for v in head) and
                all(type(v) in (int, float) and v == 0 for v in offset), "invalid start")
        state["heads"][who] = list(head)
    if mode == "full":
        state["private"] = {k:[list(row) for row in base["shared"]] for k in OWNERS}
    elif mode == "shared":
        state["shared"] = [list(row) for row in base["shared"]]
    elif mode in ("linear", "linear_gated"):
        state["linear"] = {k:[0.]*4 for k in OWNERS}
    return state


def _model(base, state, who):
    if state["mode"] == "full":
        rows = state["private"][who]
    elif state["mode"] == "shared":
        rows = state["shared"]
    else:
        rows = base["shared"]
    return dict(shared=rows, heads=state["heads"])


def _read(rows, head, offset, x):
    """Fixed hidden features. The linear residual includes the raw input bias."""
    h = [math.tanh(sum(a*b for a,b in zip(row, x, strict=True))) for row in rows]
    z = sum(a*b for a,b in zip(head[:-1], h, strict=True)) + head[-1]
    if offset is not None:
        z += sum(a*b for a,b in zip(offset, x, strict=True))
    require(math.isfinite(z), "nonfinite logit")
    return h, 1./(1.+math.exp(-max(-40., min(40., z))))


def predict(base, state, owner, x):
    require(owner in OWNERS and state["mode"] in MODES and len(x) == 4 and x[3] == 1
            and all(math.isfinite(v) for v in x), "invalid prediction")
    rows = _model(base, state, owner)["shared"]
    offset = state["linear"][owner] if "linear" in state else None
    return _read(rows, state["heads"][owner], offset, x)[1]


def _update(base, state, who, x, y):
    if state["mode"] in ("shared", "full"):
        rate = .1 if state["mode"] == "shared" else 1.
        net.step(_model(base, state, who), who, (x, y), rate, 1.)
        return
    head = state["heads"][who]
    offset = state["linear"][who] if "linear" in state else None
    h, p = _read(base["shared"], head, offset, x)
    # Both vectors use the same pre-update error.
    for i, v in enumerate(h+[1.]):
        head[i] -= net.BASE_RATE*((p-y)*v)
    if offset is not None:
        for i, v in enumerate(x):
            offset[i] -= net.BASE_RATE*((p-y)*v)


def train(base, heads, groups, mode, teacher):
    """Pick and score both heads before querying the teacher or updating either."""
    require(len(groups) == 24 and callable(teacher), "invalid schedule")
    state = _initial(base, heads, mode)
    spent, seen, selections = 0, set(), []
    picks = {k:[] for k in OWNERS}
    for n, group in enumerate(groups):
        require(set(group) == set(OWNERS), "missing pool")
        chosen, offers, votes = {}, {}, {}
        for who, peer in (("a","b"), ("b","a")):
            pool = group[who]
            validate(base, pool)
            require(seen.isdisjoint(pool), "repeated observation")
            seen.update(pool)
            margins = [abs(predict(base, state, who, x)-.5) for x in pool]
            spent += len(margins)
            ids = sorted(sorted(range(32), key=margins.__getitem__)[:8])
            chosen[who] = ids
            if mode == "linear_gated":
                pairs = [(state["heads"][k], state["linear"][k]) for k in (who, peer)]
                offers[who] = exchange11d.options(*pairs)
                votes[who] = [[_read(base["shared"], *offers[who][sign], pool[i])[1] >= .5
                               for i in ids] for sign in (0, 1, -1)]
                spent += sum(map(len, votes[who]))
        labels = {}
        for who in OWNERS:
            ys = [teacher(who, i, group[who][i]) for i in chosen[who]]
            require(all(type(y) is int and y in (0, 1) for y in ys), "invalid label")
            labels[who] = ys
            if mode == "linear_gated":
                errors = [sum(v != y for v,y in zip(row, ys, strict=True)) for row in votes[who]]
                sign = exchange11d.pick("gated", who, errors)
                picks[who].append(sign)
                state["heads"][who], state["linear"][who] = offers[who][sign]
        for j in range(8):
            for who in (OWNERS if n%2 == 0 else OWNERS[::-1]):
                _update(base, state, who, group[who][chosen[who][j]], labels[who][j])
        selections.append(chosen)
    log = dict(updates=sum(len(ids) for row in selections for ids in row.values()),
               forwards=spent, selections=digest(selections))
    if mode == "linear_gated":
        log["picks"] = picks
    return state, log
