"""C5. Reproject a disposable working matrix after each switch update."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import tempfile

import core11c as core
from inquiry11c import choose
from preschool_course11 import freeze
from trial_local11c import decision as validate_previous, SEEDS as PREVIOUS
from trial_pt11c import changes, flags, follow, panel, prerequisites, ROOT
from trial_rates07 import examples, step
from vibeweights.local11c import local, pack, project, restore
from vibeweights.pt11c import OLD, SWITCH, SUBJECT_ORDER
from vibeweights.school10 import digest, encode, require

SEEDS = tuple(range(601,617))
PHASES = ("after","fresh")
ARMS = ("full", "post", "online", "random")


def fit(base, seed, mode):
    """Only choose() sees unlabeled menus. No access to exam or old heads' scores."""
    model = deepcopy(base)
    require(mode in ("random", "uncertain"), "unexpected selection")
    events = []
    for group in core.pools(seed):
        indices = choose(model,group,mode)
        require(len(indices)==8 and indices == sorted(set(indices)) and
                all(type(i) is int and 0<=i<32 for i in indices), "invalid index")
        for i in indices:
            x = group[i]
            a,b,c,_ = x
            step(model,"switch",(x,int(5*a-7*b+3*c>0)),1.,1.)
            head = model["heads"]["switch"]
            offset = project(base,model)
            model = local(base,head,offset)
        events.append(indices)
    require(len(events)==24, "wrong dose")
    return encode([head, offset]), digest(events)


def prepare(base, seed, inventory):
    origin = digest(base)
    blocked = inventory.copy()
    for group in core.pools(seed):
        require(len(group)==len(set(group))==32 and blocked.isdisjoint(group), "repeated pool")
        blocked.update(group)
    states, log = core.train(base,seed,1.,"uncertain",inventory)
    full = states[24]
    saved = {"post":encode([full["heads"]["switch"],project(base,full)])}
    choices = {"full":log["selections"]}
    for key, mode in (("online","uncertain"), ("random","random")):
        saved[key], choices[key] = fit(base,seed,mode)
    practice = []
    for n in range(96):
        subject = ("old_a","old_b")[n%2]
        for x,y in examples(subject, f"pt11c5-old-{n}", 8, seed):
            require(tuple(x) not in blocked, "repeated lesson")
            blocked.add(tuple(x))
            practice.append((subject, (x, y)))
    later, _ = follow(base,None,.1,practice)
    require(digest(base)==origin, "base mutation")
    return base, later, full, saved, choices, blocked


def assess(seed, frozen):
    base, later, full, saved, choices, reserved = frozen
    stamp = digest([base,later,full,saved])
    blocked = reserved.copy()
    scores = {}
    for phase, current in zip(PHASES,(base,later),strict=True):
        data = panel(seed,phase,blocked)
        prior = flags((base,base),data)
        old = flags((current,current),data)
        results = {"before":[sum(prior[s]) for s in SUBJECT_ORDER],
                   "old":[changes(prior[s],old[s]) for s in SUBJECT_ORDER[1:]]}
        for key in ARMS:
            private = full if key=="full" else local(current,*json.loads(saved[key]))
            got = flags((current,private),data)
            require(all(old[s] == got[s] for s in SUBJECT_ORDER[1:]), "old skill affected")
            results[key] = changes(prior["switch"],got["switch"])
        scores[phase] = results
    require(digest([base,later,full,saved])==stamp, "test mutation")
    return dict(seed=seed, selections=choices, scores=scores)


def decision(rows):
    require(tuple(r["seed"] for r in rows) == SEEDS, "missing or repeated start")
    for row in rows:
        require(set(row["selections"]) == {"full","online","random"} and
                all(isinstance(s,str) and len(s)==64 for s in row["selections"].values()),
                "missing selection receipt")
    summary = {}
    for phase in PHASES:
        blocks = [r["scores"][phase] for r in rows]
        for block in blocks:
            require(set(block)==set(ARMS)|{"before","old"} and len(block["old"])==4
                    and len(block["before"])==5, "incomplete comparisons")
            groups = [(SWITCH,block["before"][0],block[k]) for k in ARMS]
            groups.extend((OLD,b,r) for b,r in zip(block["before"][1:],block["old"],strict=True))
            for limit,prior,record in groups:
                hits,lost,gained = record
                require(all(type(v) is int and 0<=v<=limit for v in (prior,hits,lost,gained))
                        and lost <= prior and gained <= limit-prior and prior-lost+gained == hits,
                        "inconsistent transition")
                if limit==OLD and phase=="after":
                    require(lost==gained==0, "old skill changed")
        comparisons = {}
        for key in ("full","post","random"):
            diff = [b["online"][0]-b[key][0] for b in blocks]
            wins = sum(d>0 for d in diff)
            passed = (200*sum(diff)>=-len(rows)*SWITCH if key=="full" else sum(diff)>0 and wins>=9)
            comparisons[key] = dict(delta=sum(diff),wins=wins,ties=diff.count(0),passes=passed)
        summary[phase] = comparisons
    return dict(comparisons=summary,
                transfer_pass=all(v[k]["passes"] for v in summary.values() for k in ("full","post")),
                active_pass=all(v["random"]["passes"] for v in summary.values()),
                autonomous_release=False,grade_one=False)


def aggregate(rows):
    root = ROOT/"docs/evidence/pt11"
    parent = json.loads((root/"local11c.json").read_text(encoding="utf-8"))
    ancestor = json.loads((root/"pt11c.json").read_text(encoding="utf-8"))
    require(parent["seeds"]==list(PREVIOUS) and not set(SEEDS).intersection(PREVIOUS) and
            parent["parent"]==digest(ancestor) and ancestor["parent"]==prerequisites() and
            validate_previous(parent["rows"])==parent["decision"], "wrong parent")
    return dict(protocol="pt11c5-v1", parent=digest(parent), subjects=SUBJECT_ORDER,
                rows=rows, decision=decision(rows))


def run(root):
    prerequisites()
    root.mkdir(exist_ok=True,parents=True)
    require(not any(root.iterdir()), "empty journal directory required")
    frozen = []
    for seed in SEEDS:
        models,_,inventory = freeze(root,seed)
        state = prepare(models["spaced96"],seed,inventory)
        base, _, _, saved, choices, _ = state
        body, stamp = pack(base, saved["online"], choices["online"], seed)
        path = root/f"switch-{seed}.json"
        path.write_text(body,encoding="utf-8")
        saved["online"] = encode(restore(base,path.read_text(encoding="utf-8"),stamp,
                                        seed,choices["online"]))
        frozen.append(state)
    return aggregate([assess(seed,state) for seed,state in zip(SEEDS,frozen,strict=True)])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--journal-dir", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        print(encode(run(args.journal_dir or Path(tmp))))
