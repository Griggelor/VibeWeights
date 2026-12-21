"""C4. Fit in a disposable copy. Transfer four numbers and the existing head."""
import json
from pathlib import Path
import tempfile

import core11c as core
from vibeweights.pt11c import decision as validate_parent
from imagine11c import train_generated
from preschool_course11 import freeze
from trial_pt11c import changes, flags, follow, panel, prerequisites
from trial_rates07 import examples
from vibeweights.local11c import local, project
from vibeweights.pt11c import OLD, SWITCH, SUBJECT_ORDER
from vibeweights.school10 import digest, encode, require

SEEDS = tuple(range(501,517))
PHASES = ("after","later","fresh")
ARMS = ("head","rank_one","full","slow","random","generated","mixed")


def prepare(start, seed, inventory):
    initial = digest(start)
    blocked = set(inventory)
    for group in core.pools(seed):
        blocked.update(group)
    models, counts = {}, {}
    for key in ("full","slow","random","generated","mixed"):
        if key in ("generated","mixed"):
            states, log = train_generated(start,seed,inventory,rate=1.,mixed=key=="mixed")
            counts[key] = log["synthetic"]
            blocked.update(log["queries"])
        else:
            states, log = core.train(start,seed,.1 if key=="slow" else 1.,
                                     "random" if key=="random" else "uncertain", inventory)
        require(log["cost"] == {"updates":192,"forwards":768}, "training budget")
        models[key] = states[24]
    # The compressed form contains neither the source model nor a snapshot of its core.
    payload = encode([models["full"]["heads"]["switch"], project(start, models["full"])])
    head, offset = json.loads(payload)
    require(len(offset)==4 and len(head)==5, "unexpected size")
    practice = []
    for n in range(96):
        subject = ("old_a","old_b")[n%2]
        for x,y in examples(subject, f"pt11c4-old-{n}", 8, seed):
            require(tuple(x) not in blocked, "repeated lesson")
            blocked.add(tuple(x))
            practice.append((subject, (x, y)))
    later, _ = follow(start, None, .1, practice)
    require(digest(start) == initial, "contaminated origin")
    return start, later, models, payload, counts, blocked


def assess(seed, frozen):
    start, later, copies, payload, counts, inventory = frozen
    blocked = inventory.copy()
    scores = {}
    for split in ("same","fresh"):
        data = panel(seed, split, blocked)
        baseline = flags((start,start), data)
        scores[split+"_before"] = [sum(baseline[s]) for s in SUBJECT_ORDER]
        for phase in (("after","later") if split=="same" else ("fresh",)):
            current = start if phase == "after" else later
            head, offset = json.loads(payload)
            variants = dict(copies, head=local(current,head,[0.]*4),
                            rank_one=local(current,head,offset))
            control = flags((current,current), data)
            scores[phase] = {}
            for key, private in variants.items():
                got = flags((current,private), data)
                require(all(got[s]==control[s] for s in SUBJECT_ORDER[1:]), "leaked private state")
                scores[phase][key] = changes(baseline["switch"],got["switch"])
            scores[phase]["old"] = [changes(baseline[s],control[s]) for s in SUBJECT_ORDER[1:]]
    return dict(seed=seed, scores=scores, synthetic=counts)


def compare(rows, phase, left, right):
    delta = [r["scores"][phase][left][0]-r["scores"][phase][right][0] for r in rows]
    return dict(delta=sum(delta), wins=sum(d>0 for d in delta), ties=delta.count(0))


def decision(rows):
    require(tuple(r["seed"] for r in rows)==SEEDS, "missing or repeated start")
    for row in rows:
        require(set(row["synthetic"]) == {"generated","mixed"} and
                all(type(row["synthetic"][k]) is int and 0 <= row["synthetic"][k] <= cap
                    for k,cap in (("generated",192),("mixed",96))), "invalid design count")
        scores = row["scores"]
        for name in ("fresh_before","same_before"):
            require(len(scores[name]) == 5 and all(type(v) is int and 0 <= v <= size for v,size
                    in zip(scores[name], [SWITCH]+[OLD]*4)), "invalid baseline")
        for phase in PHASES:
            source = scores["fresh_before" if phase=="fresh" else "same_before"]
            group = scores[phase]
            require(set(group)==set(ARMS)|{"old"} and len(group["old"])==4, "missing comparison")
            for key in ARMS:
                hits,lost,gained = group[key]
                require(all(type(v) is int and v>=0 for v in group[key]) and lost<=source[0]
                        and gained<=SWITCH-source[0] and source[0]-lost+gained==hits, "switch counts")
                if phase=="later" and key not in ("head", "rank_one"):
                    require(group[key] == scores["after"][key], "private copy changed")
            for before, record in zip(source[1:], group["old"], strict=True):
                hits,lost,gained = record
                require(all(type(v) is int and v>=0 for v in record) and lost<=before
                        and gained<=OLD-before and before-lost+gained==hits, "old counts")
                if phase=="after":
                    require(lost==gained==0, "old skill changed")
    compression = {}
    for phase in ("after","fresh"):
        full = compare(rows,phase,"rank_one","full")
        head = compare(rows,phase,"rank_one","head")
        compression[phase] = dict(full=full,head=head,passes=200*full["delta"]>=-SWITCH*len(rows)
                                  and head["delta"]>0 and head["wins"]>=9)
    mix = {key:compare(rows,"after","mixed",key) for key in ("full","generated")}
    return dict(compression=compression, transfer_pass=all(v["passes"] for v in compression.values()),
                mixed=mix, mixed_pass=all(v["delta"]>0 and v["wins"]>=9 for v in mix.values()),
                autonomous_release=False, grade_one=False)


def aggregate(rows):
    parent = json.loads((Path(__file__).resolve().parents[1]/"docs/evidence/pt11/pt11c.json")
                        .read_text(encoding="utf-8"))
    require(validate_parent(parent) == parent["decision"] and
            parent["parent"] == prerequisites() and not set(SEEDS).intersection(parent["seeds"]),
            "wrong comparison")
    return dict(protocol="pt11c4-v1", parent=digest(parent), seeds=SEEDS, rows=rows,
                subjects=SUBJECT_ORDER, decision=decision(rows))


def run(root):
    prerequisites()
    frozen = []
    for seed in SEEDS:
        models,_,inventory = freeze(root,seed)
        frozen.append(prepare(models["spaced96"],seed,inventory))
    return aggregate([assess(seed,state) for seed,state in zip(SEEDS,frozen,strict=True)])


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        print(encode(run(Path(tmp))))
