"""PT11D: freeze paired trajectories before any exam or joint story is scored."""
import argparse
from collections import Counter
import json
from pathlib import Path
import tempfile

import controls11d as controls
import exchange11d
from lesson11d import (OWNERS, VERSION, WORLDS, course, initial, pools, read,
                       repair, summary, teach)
from preschool_course11 import freeze
import stories11d as stories
from trial_preschool11 import ROOT, WORLDS as WORDS, lesson
from trial_projected11c import decision as previous
from trial_pt11c import changes, follow, prerequisites
from trial_rates07 import SUBJECTS, examples, rng
from trial_school10 import probability
from vibeweights.local11c import local
from vibeweights.school10 import digest, encode, require

SEEDS = tuple(range(701,717))
N = 512
OLD = 256
SCORE = ("a", "b", "both", "different", "both_different")


def parent():
    prerequisites()
    folder = ROOT/"docs/evidence/pt11"
    prior = json.loads((folder/"projected11c.json").read_text(encoding="utf-8"))
    require(prior["protocol"]=="pt11c5-v1" and previous(prior["rows"])==prior["decision"]
            and prior["decision"]["transfer_pass"] and prior["decision"]["active_pass"]
            and not set(SEEDS).intersection(r["seed"] for r in prior["rows"]), "PT11C5 not verified")
    return digest(prior)


def reserve(seen,x):
    require(x not in seen, "exam or teaching overlap")
    seen.add(x)


def train(base, seed, world, inventory, folder=None):
    heads, groups = initial(base,seed), pools(seed)
    before = digest([base,heads,groups])
    seen = set(inventory)
    for group in groups:
        for owner in OWNERS:
            for x in group[owner]:
                reserve(seen,x)
    practice = []
    for n in range(96):
        subject = ("old_a","old_b")[n%2]
        for x,y in examples(subject, f"{VERSION}-later-{n}", 8, seed):
            reserve(seen,tuple(x))
            practice.append((subject, (x, y)))
    future,_ = follow(base,None,.1,practice)
    states = {"before":{k:local(base,*heads[k]) for k in OWNERS}}
    logs, runs = {}, {}
    for mode in exchange11d.MODES:
        run = course(base,seed,world,mode,groups)
        for n in (8,24):
            states[f"{mode}@{n}"] = read(base,world,run,n)
        states[mode+"@later"] = read(base,world,run,24,future)
        logs[mode], runs[mode] = summary(run),run

    faults, diagnostics = repair(base,seed,world,groups,runs["gated"],runs["solo"])
    states.update(faults)
    for mode in controls.MODES:
        state, logs[mode] = controls.train(base,heads,groups,mode,lambda o,i,x:teach(world,o,x))
        require(logs[mode]["updates"]==384 and
                logs[mode]["forwards"]==(2688 if mode=="linear_gated" else 1536), "control budget")
        states[mode+"@24"] = state
        if mode=="shared":
            shared = dict(base, shared=state["shared"])
            later_shared,_ = follow(shared,None,.1,practice)
            states[mode+"@later"] = dict(state,shared=later_shared["shared"],
                                           old_heads=later_shared["heads"])
        else:
            states[mode+"@later"] = state
    require(digest([base,heads,groups])==before, "changed training inputs")
    if folder is not None:
        path = folder/f"{seed}-{world}.json"
        payload = encode(dict(seed=seed,world=world,origin=base,models=states,runs=runs,
                              checks=diagnostics,logs=logs))
        path.write_text(payload,encoding="utf-8")
        require(path.read_text(encoding="utf-8")==payload, "journal error")
    return base, future, states, logs, diagnostics, seen


def predict(base,state,owner,x):
    if owner in SUBJECTS:
        if state.get("mode")=="shared":
            shared = dict(shared=state["shared"],heads=state.get("old_heads",base["heads"]))
            return probability(shared,owner,x)
        return probability(base,owner,x)
    require(owner in OWNERS, "unknown subject")
    if "mode" in state:
        return controls.predict(base,state,owner,x)
    return probability(state[owner],"switch",x)


def old_panel(seed,split,blocked):
    dataset = {s:examples(s,f"{VERSION}-old-{split}",OLD,seed) for s in SUBJECTS}
    for rows in dataset.values():
        for x,_ in rows:
            reserve(blocked,tuple(x))
    return dataset


def old_flags(base,data):
    return {s:[(probability(base,s,x)>=.5)==y for x,y in rows] for s,rows in data.items()}


def score(seed,world,frozen):
    base,future,states,logs,diagnostics,seen = frozen
    blocked, results, old, impacts = seen.copy(), {}, {}, {}
    for split in ("same","fresh"):
        random = rng(VERSION,"assessment",split,seed)
        signals = [tuple(random.uniform(-1,1) for _ in range(3))+(1.,) for _ in range(N)]
        for x in signals:
            reserve(blocked,x)
        target = {o:[stories.truth(o,x[:3],world) for x in signals] for o in OWNERS}
        diff = [u!=v for u,v in zip(target["a"],target["b"],strict=True)]
        data = old_panel(seed,split,blocked)
        prior = old_flags(base,data)
        legacy = {"before":prior, "later":old_flags(future,data)}
        for name,model in (("shared",states["shared@24"]),("shared_later",states["shared@later"])):
            legacy[name] = old_flags(dict(shared=model["shared"],
                                          heads=model.get("old_heads",base["heads"])),data)
        for name,now in legacy.items():
            old[split+"_"+name] = [changes(prior[s],now[s]) for s in SUBJECTS]

        truth_flags = {}
        for tag,state in states.items():
            delayed = tag.endswith("@later")
            if split=="fresh" and tag!="before" and not delayed:
                continue
            current = future if delayed else base
            check = ("shared_later" if delayed else "shared") if tag.startswith("shared@") else (
                "later" if delayed else "before")
            for s in SUBJECTS:
                old_hits = [(predict(current,state,s,x)>=.5)==y for x,y in data[s]]
                require(old_hits==legacy[check][s], "old decisions differ from intended core")
            flags = [[(predict(current,state,o,x)>=.5)==y
                      for x,y in zip(signals,target[o],strict=True)] for o in OWNERS]
            key = tag if split=="same" else tag.split("@")[0]+"@fresh"
            together = [a and b for a,b in zip(*flags,strict=True)]
            results[key] = [sum(flags[0]),sum(flags[1]),sum(together),sum(diff),
                            sum(both and d for both,d in zip(together,diff,strict=True))]
            truth_flags[tag] = flags
        if split=="same":
            for key, details in diagnostics["changes"].items():
                ref = "solo@24" if key=="solo_fault" else "gated@24"
                impacts[key] = [changes(x,y) for x,y in zip(truth_flags[ref],truth_flags[key],strict=True)]
                if key=="solo_fault":
                    require(impacts[key][1][1:]==[0,0], "isolated partner changed")
    return dict(seed=seed, scores=results, old=old, effects=impacts, repair=diagnostics,
                picks={k:v["picks"] for k,v in logs.items() if "picks" in v},
                selections=digest({k:v["selections"] for k,v in logs.items()})),blocked


def story_exam(seed,world,frozen,books,blocked):
    base,future,states = frozen[:3]
    results = {}
    example = None
    for later in (False,True):
        cases = stories.panel(f"{seed}-{'later' if later else 'initial'}")
        for case in cases:
            for x in case.signals:
                reserve(blocked,x+(1.,))
        for mode in (("gated",) if later else ("gated","solo","blind","full","linear_gated","swapped")):
            key = ("gated" if mode=="swapped" else mode)+("@later" if later else "@24")
            model = states[key]
            def estimate(o,x):
                if mode=="swapped":
                    o = "a" if o=="b" else "b"
                return predict(future if later else base,model,o,x+(1.,))
            preds = [tuple(estimate(o,x) for o,x in zip(c.owners,c.signals,strict=True)) for c in cases]
            results["later" if later else mode] = stories.evaluate(cases,preds,books,world)
            if seed==SEEDS[0] and mode=="gated" and not later:
                example = stories.trace(cases[0],preds[0],books[0],world)
                example["probabilities"] = [round(p,8) for p in example["probabilities"]]
    return results,example


def assess(seed, world, frozen, books):
    stamp = digest(frozen[:5])
    row,blocked = score(seed,world,frozen)
    story,example = story_exam(seed,world,frozen,books,blocked)
    row["story"] = [story[k][a][metric] for k in ("gated","later") for a,metric in
                    (("hard","wrong"),("selective","wrong"),("selective","abstain"))]
    require(digest(frozen[:5])==stamp,"exam changed models")
    return row,story,example


def aggregate(rows, source):
    from vibeweights.joint11d import decision
    report = dict(protocol=VERSION,parent=source,subjects=SUBJECTS,measures=SCORE,
                  work=dict(forwards=2688, control_forwards=1536, updates=384, follow=768),
                  worlds={})
    for world in WORLDS:
        entries, totals = [], {}
        for row,story,example in rows[world]:
            entries.append(row)
            for name, arms in story.items():
                group = totals.setdefault(name,{k:Counter() for k in stories.ARMS})
                for k, counts in arms.items():
                    group[k].update(counts)
        report["worlds"][world] = dict(rows=entries,stories=totals,trace=rows[world][0][2])
    return dict(**report,decision=decision(report))


def run(folder):
    source = parent()
    folder.mkdir(exist_ok=True,parents=True)
    require(not any(folder.iterdir()), "empty journal directory required")
    frozen = {}
    for seed in SEEDS:
        states,_,inv = freeze(folder,seed)
        for world in WORLDS:
            frozen[seed,world] = train(states["spaced96"],seed,world,inv,folder)
    books = [lesson(i,roles)["taught"] for i,roles in enumerate(WORDS)]
    rows = {w:[assess(s,w,frozen[s,w],books) for s in SEEDS] for w in WORLDS}
    return aggregate(rows,source)


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--journal-dir",type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        print(encode(run(args.journal_dir or Path(tmp))))
