"""Audit PT11E5 from retained per-world records, without loading a score report.

PYTHONPATH=src python tests/replay_offers11e.py --journal-dir DIR
"""
import argparse
from collections import Counter
import json
import math
from pathlib import Path

from replay11d import encode, starting_pair, stream
from replay11e import ROLES, check, compare, project, relation, signal, uncertain
from test_exchange_audit11d import infer, learn

WORLDS = ("near", "far", "unrelated", "gap", "slit", "inner", "island", "noise")
METHODS = ("surprise", "coverage", "random")


def teacher(seed, world):
    theta = stream(f"pt11e5-v1:angle:{seed}").uniform(0, 2*math.pi)
    island = (.55*math.cos(theta), .55*math.sin(theta))

    def classify(o, v):
        x,y,z,_ = v
        if o == "a":
            return int(5*x+3*z > 7*y)
        if world == "unrelated":
            return int(x+y > z)
        if world == "far":
            return int(7*y+3*z > 5*x)
        normal = int(5*x > 7*y+2*z)
        if z != 0 or world in ("near", "noise"):
            return normal
        if world == "inner":
            return normal ^ int(x*x+y*y < .25)
        if world == "island":
            return normal ^ int(math.dist((x,y), island) < .16)
        width = math.pi/16 if world == "gap" else math.pi/40
        return normal ^ int(abs(math.remainder(math.atan2(y,x)-theta,2*math.pi)) < width)
    return classify


def choose(seed, o, method, initial, offers, core, pair):
    if method == "random":
        return stream(f"pt11e5-v1:random:{seed}:{o}").sample(range(64),40)
    if method == "surprise":
        scores = [abs(infer(core,pair,v)[1]-y) for v,y in offers]
        return sorted(range(64), key=scores.__getitem__, reverse=True)[:40]

    # Recompute every nearest neighbour distance after each new question.
    seen = list(initial)
    remaining = list(range(64))
    selected = []
    for _ in range(40):
        best = max(remaining, key=lambda i:min(math.dist(offers[i][0], v) for v in seen))
        remaining.remove(best)
        seen.append(offers[best][0])
        selected.append(best)
    return selected


def review(seed, method, data, core, truth, inputs, stats):
    case = data["cases"][method]
    heads = {"own":{}, "blind":{}}
    wrong = []
    mismatches = 0
    for o in ROLES:
        pair = data["origin"][o]
        offers = data["offers"][o]
        check(len(offers) == 64, method, o, "incomplete offer")
        ids = choose(seed, o, method, data["initial"], offers, core, pair)
        questions = [[i, truth(o,offers[i][0])] for i in ids]
        check(questions == case["checked"][o], method, o, "questions or confirmations")
        mismatches += sum(y != offers[i][1] for i,y in questions)
        confirmed = [(offers[i][0],y) for i,y in questions]
        remainder = [row for i,row in enumerate(offers) if i not in ids]
        check(len(remainder) == 24, method, o, "wrong size of remainder")
        wrong.append(sum(truth(o,x) != y for x,y in remainder))
        updated = learn(core,pair,confirmed)
        heads["own"][o] = learn(core,updated,confirmed[:24])
        heads["blind"][o] = learn(core,updated,remainder)
    released = mismatches == 0
    check(released is case["released"] and wrong == case["audit"], method, "decision")
    heads["accepted"] = heads["blind" if released else "own"]
    stats["checked"] += 80
    stats["released"] += released
    stats["contradictions"] += mismatches
    stats["false_releases"] += released and any(wrong)
    stats["blocked_clean"] += not released and not any(wrong)
    stats["accepted_errors"] += sum(wrong) if released else 0
    stats["avoided_errors"] += sum(wrong) if not released else 0
    for key, pair in heads.items():
        correct = {}
        for o in ROLES:
            recorded = case["models"][key][o]
            compare(pair[o],recorded,stats,(method,key,o))
            correct[o] = set()
            for i,x in enumerate(inputs):
                decision = infer(core,pair[o],x)[1] >= .5
                check(decision == (infer(core,recorded,x)[1]>=.5), method,key,o,i,"prediction")
                if decision == truth(o,x):
                    correct[o].add(i)
            stats["decisions"] += len(inputs)
        both = len(correct["a"] & correct["b"])
        check(case["results"][key] == [len(correct["a"]),len(correct["b"]),both],
              method, key, "scores")
        stats[key+"_both"] += both


def reconstruct(seed, world, data, base, inputs, stats):
    truth = teacher(seed,world)
    offset = stream(f"pt11e-v1:offset:{seed}").uniform(.03,.23)
    samples = []
    heads = starting_pair(base, seed)
    core = base["shared"]
    for axis in range(3):
        group = []
        for i in range(8):
            angle = offset + i*math.pi/4
            x = [math.cos(angle),math.sin(angle),1.]
            x.insert(axis,0.)
            group.append(x)
        samples.append(group)
        for o in ROLES:
            heads[o] = learn(core,heads[o],[(x,truth(o,x)) for x in group])
    proposal = relation([[(truth("a",x),truth("b",x)) for x in group] for group in samples])
    check((data is None) == (proposal is None), "proposal coverage")
    if proposal is None:
        stats["skipped"] += 1
        return
    axis,inverse = proposal
    check(axis == data["axis"] and inverse is data["inverse"], "plane or polarity")
    check(all(math.dist(a,b)<1.e-14 for a,b in zip(samples[axis],data["initial"],strict=True)),
          "initial plane")
    check(set(data["cases"]) == set(METHODS), "incomplete comparisons")
    seen = [x for group in samples for x in group]
    offered = {o:[] for o in ROLES}
    r = stream(f"pt11e-v1:offers:{seed}")
    for _ in range(16):
        for sender,receiver in (("a","b"),("b","a")):
            raw = [signal(r) for _ in range(32)]
            plane = [project(x,axis) for x in raw[:16]]
            seen.extend(raw+plane)
            restricted = uncertain(core,heads[sender],plane,4)
            general = uncertain(core,heads[sender],raw[16:],4)
            batch = [(x,truth(sender,x)) for x in restricted+general]
            heads[sender] = learn(core,heads[sender],batch)
            offered[receiver].extend([x,y^int(inverse)] for x,y in batch[:4])
    check(len(set(map(tuple,seen+inputs))) == len(seen)+len(inputs), "contamination")
    for o in ROLES:
        if world == "noise":
            j = stream(f"pt11e5-v1:noise:{seed}:{o}").randrange(64)
            offered[o][j][1] ^= 1
        compare(heads[o], data["origin"][o], stats, ("origin",o))
    check(encode(offered) == encode(data["offers"]), "offered examples")
    stats["proposals"] += 1
    # Carry the independently learned states through all remaining checks.
    replay = dict(data, origin=heads, offers=offered)
    for method in METHODS:
        review(seed, method, replay, core, truth, inputs, stats[method])


def audit(folder):
    totals = {w:dict(proposals=0,skipped=0,max_abs_error=0.,**{k:Counter() for k in METHODS})
              for w in WORLDS}
    for seed in range(821,837):
        r = stream(f"pt11e5-v1:exam:{seed}")
        inputs = [signal(r) for _ in range(256)] + [project(signal(r),2) for _ in range(256)]
        base = None
        for world in WORLDS:
            journal = json.loads((folder/f"{seed}-{world}.json").read_text(encoding="utf-8"))
            check(journal["seed"] == seed and journal["world"] == world, seed, world)
            check(base is None or base == journal["base"], seed, world, "changed base")
            base = journal["base"]
            try:
                reconstruct(seed, world, journal["data"], base, inputs, totals[world])
            except ValueError as exc:
                raise ValueError(f"{seed}/{world}: {exc}") from exc
    return totals


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--journal-dir", type=Path, required=True)
    print(encode(audit(parser.parse_args().journal_dir)))
