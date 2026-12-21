"""Independent scalar replay of the saved PT11E classrooms.

Run from the project root: PYTHONPATH=src python tests/replay11e.py --journal-dir DIR
No training code or versioned results are used to construct the reference path.
"""
import argparse
from collections import Counter
import json
import math
from pathlib import Path

from replay11d import encode, starting_pair, stream
from test_exchange_audit11d import infer, learn

ROLES = ("a", "b")
WORLDS = ("near", "far", "unrelated", "gap", "slit", "inner")


def make_teacher(world, probes):
    x0,y0,_,_ = probes[2][0]
    start = math.atan2(y0,x0)

    def truth(who, v):
        x,y,z,_ = v
        if who == "a":
            return 5*x+3*z > 7*y
        if world == "unrelated":
            return x+y > z
        if world == "far":
            return 7*y+3*z > 5*x
        normal = 5*x > 7*y + 2*z
        if z != 0 or world == "near":
            return normal
        if world == "inner":
            return normal != (x*x+y*y < .25)
        center, width = (math.pi/8, math.pi/16) if world == "gap" else (math.pi/16,math.pi/40)
        shift = math.remainder(math.atan2(y,x)-start-center, 2*math.pi)
        return normal != (abs(shift) < width)
    return truth


def check(ok, *where):
    if not ok:
        raise ValueError(f"PT11E replay mismatch: {where}")


def signal(r):
    return tuple(r.uniform(-1, 1) for _ in range(3)) + (1.,)


def relation(observations):
    """Compare bit patterns and rule out any ambiguous axis."""
    matches = []
    for axis, pairs in enumerate(observations):
        bits = [sum(int(v) << i for i,v in enumerate(column)) for column in zip(*pairs)]
        if bits[0] not in (0,255) and bits[0] ^ bits[1] in (0,255):
            matches.append((axis,bits[0] != bits[1]))
    return matches[0] if len(matches) == 1 else None


def farthest(seen, candidates, count):
    """Rescan all pairs using squared chord length, largest nearest distance first."""
    def direction(x):
        return tuple(v/math.hypot(*x[:3]) for v in x[:3])

    known = list(map(direction, seen))
    pool = list(map(direction, candidates))
    indices = []
    for _ in range(count):
        def similarity(i):
            d = min(math.dist(pool[i], y) for y in known)
            return round(1-d*d/2, 12)
        i = min((i for i in range(len(pool)) if i not in indices), key=similarity)
        indices.append(i)
        known.append(pool[i])
    return indices


def uncertain(core, pair, points, count):
    margins = [abs(infer(core,pair,v)[1]-.5) for v in points]
    ranked = sorted(range(len(points)), key=margins.__getitem__)
    return [points[i] for i in sorted(ranked[:count])]


def gain(core, solo, peer, batch):
    # (a-y)^2 - (b-y)^2 factored to check the Brier score independently.
    terms = []
    for x, y in batch:
        a = infer(core, solo, x)[1]
        b = infer(core, peer, x)[1]
        terms.append((a-b)*(a+b-2*y))
    return round(1_000_000_000 * math.fsum(terms))


def enabled(scores):
    last = scores[-3:]
    return len(last) == 3 and sorted(last)[1] > 0 and sum(last) > 24_000_000


def compare(pair, saved, stats, where):
    check(len(saved) == 2 and all(math.isfinite(x) for part in saved for x in part), where)
    delta = max(abs(a-b) for reference, observed in zip(pair, saved, strict=True)
                for a,b in zip(reference, observed, strict=True))
    check(math.isfinite(delta) and delta < 1.e-10, where, "local weights", delta)
    stats["max_abs_error"] = max(stats["max_abs_error"], delta)


def project(x, axis):
    return [0. if j == axis else v for j,v in enumerate(x)]


def check_inputs(seed, data):
    offset = stream(f"pt11e-v1:offset:{seed}").uniform(.03,.23)
    shuffle = stream(f"pt11e-v1:shuffle:{seed}")
    check(len(data["calibration"]) == len(data["candidates"]) == 3, "missing plane")
    for axis in range(3):
        probes, candidates = [], []
        for j in range(64):
            theta = offset + j*math.pi/32
            v = [math.cos(theta),math.sin(theta),1.]
            v.insert(axis,0.)
            (candidates if j%8 else probes).append(v)
        shuffle.shuffle(candidates)
        for key, group in (("calibration",probes), ("candidates",candidates)):
            check(all(math.dist(x,y) < 1.e-14 for x,y in zip(group,data[key][axis],strict=True)),
                  key, axis)
    r = stream(f"pt11e-v1:menu:{seed}")
    menus = [{o:[signal(r) for _ in range(32)] for o in ROLES} for _ in range(20)]
    check(encode(menus) == encode(data["menus"]), "input generation")


def replay(base, seed, world, data, stats):
    check_inputs(seed, data)
    core = base["shared"]
    own = starting_pair(base, seed)
    probes, options = data["calibration"], data["candidates"]

    def paired(group):
        return [tuple(truth(o,x) for o in ROLES) for x in group]

    def teach_probe(group):
        for o in ROLES:
            own[o] = learn(core, own[o], [(v,truth(o,v)) for v in group])

    truth = make_teacher(world, probes)
    proposal = relation([paired(group) for group in probes])
    axis = 2 if proposal is None else proposal[0]
    check(encode(proposal) == encode(data["proposed"]) and data["axis"] == axis, "proposal")
    picks = farthest(probes[axis], options[axis], 8)
    check(picks == data["picks"], "angular probes", picks, data["picks"])
    questions = [options[axis][i] for i in picks]
    confirmed = proposal
    if proposal is not None and any((a != b) != proposal[1] for a,b in paired(questions)):
        confirmed = None
    check(encode(confirmed) == encode(data["confirmed"]), "confirmation")
    random_valid = proposal is not None and all(
        (a != b) == proposal[1] for a,b in paired(options[axis][:8]))
    stats["random_confirmed"] += random_valid
    for group in probes + [questions]:
        teach_probe(group)
    peer = own.copy()
    scores = {o:[] for o in ROLES}
    transfers = []
    check(len(data["menus"]) == len(data["history"]) == 20, "incomplete course")
    for n, (menu, saved) in enumerate(zip(data["menus"], data["history"], strict=True)):
        selected, labeled = {}, {}
        for o in ROLES:
            pool = menu[o]
            if confirmed is None:
                chosen = uncertain(core, own[o], pool, 8)
            else:
                plane = [project(x, axis) for x in pool[:8]]
                chosen = uncertain(core, own[o], plane, 2) + uncertain(core, own[o], pool[8:], 6)
            selected[o] = chosen
            labeled[o] = [(x, truth(o,x)) for x in chosen]
            g = gain(core, own[o], peer[o], labeled[o])
            scores[o].append(g)
            recorded = data["scores"][o][n]
            check(type(recorded) is int, n, o, "invalid Brier score")
            delta = abs(g-recorded)
            check(delta <= 1, n, o, "gain", delta)
            stats["score_rounding_differences"] += delta
            stats["scores_checked"] += 1
        check(selected == saved, n, "selection")
        for o, other in (("a","b"), ("b","a")):
            batch = labeled[o]
            local = [batch[0], batch[0], batch[1], batch[1]] + batch[2:]
            remote = local
            if confirmed is not None:
                sent = [(x, int(y)^int(confirmed[1])) for x,y in labeled[other][:2]]
                transfers.extend((o,x,y) for x,y in sent)
                remote = [batch[0],sent[0],batch[1],sent[1]] + batch[2:]
            own[o] = learn(core, own[o], local)
            peer[o] = learn(core, peer[o], remote)
    check(len(transfers) == (80 if confirmed is not None else 0), "transfer dose")
    errors = sum(truth(o,x)!=y for o,x,y in transfers)
    check(data["audit"] == [len(transfers), errors], "transfer audit")
    stats["proposed"] += proposal is not None
    stats["confirmed"] += confirmed is not None
    stats["transfers"] += len(transfers)
    stats["wrong_transfers"] += errors
    utility = {}
    for o in ROLES:
        check(len(data["scores"][o]) == 20 and enabled(scores[o]) == enabled(data["scores"][o]),
              o, "choice")
        use = enabled(scores[o])
        stats["peer_choices"] += use
        utility[o] = peer[o] if use else own[o]
        if use:
            retained = [(x,y) for owner,x,y in transfers if owner == o]
            stats["utility_transfers"] += len(retained)
            stats["utility_errors"] += sum(truth(o,x) != y for x,y in retained)
    return {"own":own, "peer":peer, "utility":utility}, truth


def assess(seed, data, core, heads, truth, stats):
    r = stream(f"pt11e-v1:exam:{seed}")
    inputs = [signal(r) for _ in range(256)] + [project(signal(r), 2) for _ in range(256)]
    signals = [v for field in ("calibration","candidates") for group in data[field] for v in group]
    for group in data["menus"]:
        for pool in group.values():
            signals.extend(pool)
            signals.extend(project(v, data["axis"]) for v in pool[:8])
    signals += inputs
    check(len(signals) == len(set(map(tuple,signals))), "overlap")
    for mode, pair in heads.items():
        hits = {}
        for o in ROLES:
            compare(pair[o], data["heads"][mode][o], stats, (o, mode))
            hits[o] = set()
            for i,x in enumerate(inputs):
                independent = infer(core,pair[o],x)[1] >= .5
                recorded = infer(core,data["heads"][mode][o],x)[1] >= .5
                check(independent == recorded, mode, o, i, "different exam answer")
                if independent == truth(o,x):
                    hits[o].add(i)
            stats["evaluated"] += len(inputs)
        result = [len(hits["a"]), len(hits["b"]), len(hits["a"] & hits["b"])]
        check(data["results"][mode] == result, mode, "scores", result)
        stats[mode+"_both"] += result[2]


def audit(folder):
    totals = {world:Counter(utility_transfers=0,utility_errors=0) for world in WORLDS}
    for seed in range(801,817):
        origin = None
        for world, stats in totals.items():
            journal = json.loads((folder/f"{seed}-{world}.json").read_text(encoding="utf-8"))
            check(journal["seed"] == seed and journal["world"] == world, seed, world)
            base, data = journal["base"], journal["data"]
            check(origin is None or base == origin, seed, world, "different origin")
            origin = base
            try:
                heads, truth = replay(base, seed, world, data, stats)
                assess(seed, data, base["shared"], heads, truth, stats)
                stats["journals"] += 1
            except ValueError as exc:
                raise ValueError(f"{seed}/{world}: {exc}") from exc
    return totals


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--journal-dir", type=Path, required=True)
    print(encode(audit(parser.parse_args().journal_dir)))
