"""PT11F1–4. A fixed supervised budget with no imported answers."""
import argparse
from collections import Counter
import json
from pathlib import Path
import tempfile

import roles11e
import roles11f
import trial_mixed11e as e6
from lesson11d import initial
from lesson11e import forecasts, raw, teacher
from lesson11f import (MODES, PAIRS, ROLES, VERSION, WORLDS, course, material, selected,
                      teach, withdraw_one)
from trial_partial11d import update
from trial_joint11d import ROOT, WORDS, lesson, reserve
from trial_permission11e import legacy, evaluate
from trial_rates07 import rng
from trial_school10 import probability
from preschool_course11 import freeze
from vibeweights.guard11e import restore
from vibeweights.local11c import local
from vibeweights.questions11f import accept
from vibeweights.school10 import digest, encode, require

SEEDS = tuple(range(901,917))


def parent():
    prior = json.loads((ROOT/"docs/evidence/pt11/mixed11e.json").read_text(encoding="utf-8"))
    require(prior["protocol"]==e6.VERSION and prior["parent"]==e6.source() and
            prior["decision"]==e6.e5.decision(prior["worlds"],True),"unverified PT11E")
    return digest(prior)


def panel(seed,size,split,blocked,version=VERSION):
    r = rng(version,split,seed)
    points = [raw(r) for _ in range(size)]
    for x in points:
        reserve(blocked,x)
    return points


def prepare(base,seed,world,groups):
    ask = teacher(seed,world)
    runs = {m:course(base,seed,world,m,groups,ask,inspect=m=="uncertain") for m in MODES}
    repair = withdraw_one(base,seed,world,groups,ask,runs["uncertain"])
    return runs,repair


def diagnose(base,seed,groups,run,ask,points):
    """Offline counterfactual, from exactly the same state each time."""
    heads = initial(base,seed)
    target = {o:[ask(o,x) for x in points] for o in ROLES}
    totals = {o:Counter() for o in ROLES}
    for group,event in zip(groups,run["events"],strict=True):
        actual = teach(base,heads,group,event)
        for o in ROLES:
            ids = accept(group[o],forecasts(base,heads[o],group[o]),[],[])
            own = [group[o][i] for i in ids]
            asked = selected(group,event,o)
            seen = dict(zip(asked,event[o]["labels"],strict=True))
            alternative = [(x,seen[x] if x in seen else ask(o,x)) for x in own]
            control = update(base,heads[o],alternative)
            count = sum(x not in seen for x in own)
            require(count==sum(i>=32 for i in event[o]["chosen"]),"unmatched questions")
            if count==0:
                require(actual[o]==control,"identical block diverged")
            hits = [[(p>=.5)==y for p,y in zip(forecasts(base,h,points),target[o],strict=True)]
                    for h in (actual[o],control)]
            good = sum(a and not b for a,b in zip(*hits))
            lost = sum(b and not a for a,b in zip(*hits))
            totals[o].update(extra=count,won=good,lost=lost,better=int(good>lost),
                             worse=int(lost>good),same=int(good==lost))
        heads = actual
    require(digest(heads)==digest(run["heads"]), "diagnostic drift")
    return totals


def routing(base,heads,seed,world,books,blocked):
    views = {o:local(base,*heads[o]) for o in ROLES}
    def predict(o,x):
        return probability(views[o],"switch",x)
    roles = roles11f.exam(seed,world,predict,blocked)
    require(roles["forwards"]==128,"role budget")
    stories = None
    if world in ("near","far"):
        result = roles11e.exam(seed,world,predict,books,blocked)
        stories = {m:[v["complete"],v["wrong"],v["abstain"]] for m,v in result["totals"].items()}
    return roles["routing"],stories


def assess(base,seed,world,groups,frozen,inventory,books,folder):
    runs,repair = frozen
    blocked = inventory.copy()
    ask = teacher(seed,world)
    points = panel(seed,512,"exam",blocked)
    audit = panel(seed,128,"audit",blocked)
    target = {o:[ask(o,x) for x in points] for o in ROLES}
    def grade(heads):
        flags,scores = evaluate(base,heads,points,target)
        return flags,scores[:3]
    results,records = {},{}
    for mode,run in runs.items():
        history,proof = run["checkpoint"]
        early = restore(base,run["origin"],8,history,*proof)
        events = run["events"]
        scores = grade(run["heads"])[1]
        records[mode] = dict(events=events,heads=run["heads"],results=scores)
        usage = []
        for o,other in PAIRS:
            accepted = [(x,y) for group,ev in zip(groups,events,strict=True)
                        for x,y,i in zip(selected(group,ev,o),ev[o]["labels"],ev[o]["chosen"],strict=True)
                        if i>=32]
            require(all(ask(o,x)==y for x,y in accepted),"imported answer")
            usage.append([len(accepted),sum(ask(other,x)!=y for x,y in accepted)])
        results[mode] = dict(after=scores,early=grade(early)[1],usage=usage)
    main = runs["uncertain"]
    revoked = None
    if repair is not None:
        fixed,revised,revoked = repair
        before,held,after = [grade(h)[0] for h in (main["heads"],fixed,revised)]
        def diff(u,v):
            return [sum(a!=b for a,b in zip(x,y)) for x,y in zip(u,v)]
        revoked.update(fixed=diff(before,held),reselected=diff(held,after),overall=diff(before,after))
    diagnosis = diagnose(base,seed,groups,main,ask,audit)
    roles,stories = routing(base,main["heads"],seed,world,books,blocked)
    if folder is not None:
        payload = dict(seed=seed,world=world,base=base,runs=records)
        (folder/f"{seed}-{world}.json").write_text(encode(payload),encoding="utf-8")
    return dict(seed=seed,results=results,withdrawal=revoked,diagnosis=diagnosis,roles=roles,
                stories=stories,checks=main["checks"],record=digest(records))


def one(base,seed,inventory,books,folder=None):
    stamp = digest(base)
    before = legacy(base,seed,inventory)
    groups = material(seed)
    for group in groups:
        for pool in group.values():
            for x in pool:
                reserve(inventory,x)
    frozen = {w:prepare(base,seed,w,groups) for w in WORLDS}
    require(stamp==digest(base) and before==legacy(base,seed,set()),"old skills changed")
    result = {w:assess(base,seed,w,groups,frozen[w],inventory,books,folder) for w in WORLDS}
    require(stamp==digest(base),"assessment changed core")
    return result


def aggregate(rows,source):
    from vibeweights.peer11f import decision
    groups = {w:[r[w] for r in rows] for w in WORLDS}
    return dict(protocol=VERSION,parent=source,worlds=groups,decision=decision(groups),
                costs=dict(answers=192,updates=192,solo=768,peer=960,union=1536))


def run(folder):
    source = parent()
    folder.mkdir(exist_ok=True,parents=True)
    require(not any(folder.iterdir()),"empty folder required")
    books = [lesson(i,roles)["taught"] for i,roles in enumerate(WORDS)]
    rows = []
    for seed in SEEDS:
        states,_,inv = freeze(folder,seed)
        rows.append(one(states["spaced96"],seed,inv,books,folder))
    return aggregate(rows,source)


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--journal-dir",type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        print(encode(run(args.journal_dir or Path(tmp))))
