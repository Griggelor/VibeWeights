"""F5. Adapt the sender to a partner's past selections, without access to labels."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import tempfile

import roles11f
import trial_questions11f as first
from lesson11d import initial
from lesson11e import raw, teacher
from lesson11f import (PAIRS, ROLES, WORLDS, advance, course, material, selected)
from preschool_course11 import freeze
from trial_joint11d import ROOT, reserve
from trial_permission11e import evaluate, legacy
from trial_pt11c import follow
from trial_rates07 import examples, rng
from trial_school10 import probability
from vibeweights import guard11e, needs11f, peer11f, questions11f
from vibeweights.local11c import local
from vibeweights.school10 import digest, encode, require

VERSION = "pt11f5-v1"
SEEDS = tuple(range(921,937))
ADAPTIVE = ("learned","shuffled","self")
MODES = ("solo","random","uncertain","diverse","union",*ADAPTIVE)


def parent():
    prior = json.loads((ROOT/"docs/evidence/pt11/questions11f.json").read_text(encoding="utf-8"))
    require(prior["protocol"]==first.VERSION and prior["parent"]==first.parent() and
            prior["decision"]==peer11f.decision(prior["worlds"]), "bad F1 history")
    return digest(prior)


def feedback(mode,group,event,mine):
    """The host exposes one bit per offer to the sender, never an answer."""
    require(mode in ADAPTIVE, "bad feedback mode")
    items = {}
    for o,peer in PAIRS:
        ids = event[o]["offer"]
        bits = [32+i in event[peer]["chosen"] for i in range(8)]
        if mode=="shuffled":
            bits = bits[3:]+bits[:3]
        if mode=="self":
            bits = [i in mine[o] for i in ids]
        items[o] = [(group[o][j],b) for j,b in zip(ids,bits,strict=True)]
    return items


def adaptive(base,seed,world,mode,groups,ask,*,resume=None,remove=None,stale=None):
    require(len(groups)==24 and mode in ADAPTIVE,"incomplete course")
    ctx = digest([VERSION,seed,world,mode,base,groups])
    saved = resume
    if resume is None:
        heads,log = initial(base,seed),[]
    else:
        log,receipt = resume
        log = deepcopy(log)
        heads = guard11e.restore(base,ctx,8,log,*receipt)
    stamp = digest([ctx,log])
    for n in range(len(log)+1,25):
        group = groups[n-1]
        previous = log if stale is None else stale[:n-1]
        mine = {}
        def send(pool,scores):
            if mode=="self":
                for o in ROLES:
                    mine[o] = questions11f.offer("uncertain",pool[o],scores[o])
            return {o:needs11f.propose(pool[o],[e["bits"][o] for e in previous]) for o in ROLES}
        heads,event,_ = advance(base,heads,group,ask,mode,stamp,n,remove,policy=send)
        record = dict(event=event,bits=feedback(mode,group,event,mine))
        log.append(record)
        stamp = digest([stamp,record])
        if n==8:
            proof = guard11e.seal(base,ctx,n,heads,log)
            saved = (log.copy(),proof)
            heads = guard11e.restore(base,ctx,n,log,*proof)
            stamp = digest([ctx,log])
    events = [entry["event"] for entry in log]
    require(sum(y is None for e in events for o in ROLES for y in e[o]["labels"])==int(remove is not None),
            "withdrawal not applied")
    proof = guard11e.seal(base,ctx,24,heads,log)
    final = guard11e.restore(base,ctx,24,log,*proof)
    return dict(events=events,heads=final,checkpoint=saved,origin=ctx,log=log,proof=proof)


def revise(base,seed,world,groups,ask,clean):
    events = clean["events"]
    hit = next(((n,j) for n in range(8,24) for j,i in enumerate(events[n]["a"]["chosen"])
                if i>=32),None)
    if hit is None:
        return None
    n,j = hit
    key = n+1,"a",selected(groups[n],events[n],"a")[j]
    saved = clean["checkpoint"]
    args = base,seed,world,"learned",groups,ask
    confirmed = adaptive(*args,resume=saved)
    revised = adaptive(*args,resume=saved,remove=key)
    fresh = adaptive(*args,remove=key)
    stale = adaptive(*args,resume=saved,remove=key,stale=clean["log"])
    require(confirmed==clean and revised==fresh,"feedback replay differs")
    try:
        guard11e.restore(base,clean["origin"],24,revised["log"],*clean["proof"])
    except ValueError:
        pass
    else:
        raise ValueError("old transcript accepted")
    changes = {}
    for o in ROLES:
        diff = [k for k,e in enumerate(revised["events"])
                if selected(groups[k],e,o)!=selected(groups[k],events[k],o)]
        changed = [k for k,e in enumerate(revised["events"]) if e[o]["offer"]!=events[k][o]["offer"]]
        require(all(k>n for k in diff+changed),"same-round leak")
        require(all(e[o]["offer"]==r[o]["offer"] for e,r in zip(events,stale["events"],strict=True)),
                "stale control saw new feedback")
        changes[o] = [len(changed),len(diff)]
    require(stale["heads"]["b"]==clean["heads"]["b"], "other source of contamination")
    return revised["heads"],stale["heads"],dict(round=n+1,changes=changes,exact=True)


def prepare(base,seed,world,groups):
    ask = teacher(seed,world)
    runs = {m:(adaptive if m in ADAPTIVE else course)(base,seed,world,m,groups,ask) for m in MODES}
    return runs,revise(base,seed,world,groups,ask,runs["learned"])


def assess(base,future,seed,world,groups,frozen,inventory,folder):
    runs,revision = frozen
    blocked = inventory.copy()
    ask = teacher(seed,world)
    panels = {}
    for phase in ("exam","fresh"):
        inputs = first.panel(seed,512,phase,blocked,VERSION)
        panels[phase] = inputs,{o:[ask(o,x) for x in inputs] for o in ROLES}
    def grade(heads,phase="exam"):
        flags,values = evaluate(base if phase=="exam" else future,heads,*panels[phase])
        return flags,values[:3]
    results,records = {},{}
    for m,run in runs.items():
        events = run["events"]
        history,proof = run["checkpoint"]
        early = guard11e.restore(base,run["origin"],8,history,*proof)
        after = grade(run["heads"])[1]
        records[m] = dict(events=events,heads=run["heads"],results=after)
        usage = []
        for o,peer in PAIRS:
            accepted = [(x,y) for group,ev in zip(groups,events,strict=True)
                        for x,y,i in zip(selected(group,ev,o),ev[o]["labels"],ev[o]["chosen"],strict=True)
                        if i>=32]
            require(all(ask(o,x)==y for x,y in accepted),"imported label")
            usage.append([len(accepted),sum(ask(peer,x)!=y for x,y in accepted)])
        results[m] = dict(usage=usage,early=grade(early)[1],after=after,fresh=grade(run["heads"],"fresh")[1])
    main = runs["learned"]
    revoked = None
    if revision is not None:
        clean,stale,revoked = revision
        reference,fixed,wrong = [grade(h)[0] for h in (main["heads"],clean,stale)]
        def diff(u,v):
            return [sum(a!=b for a,b in zip(x,y)) for x,y in zip(u,v)]
        revoked.update(overall=diff(reference,fixed),stale=diff(wrong,fixed))
    models = {o:local(base,*main["heads"][o]) for o in ROLES}
    roles = roles11f.exam(seed,world,lambda o,x:probability(models[o],"switch",x),blocked)
    if folder is not None:
        payload = dict(seed=seed,world=world,base=base,runs=records)
        (folder/f"{seed}-{world}.json").write_text(encode(payload),encoding="utf-8")
    return dict(seed=seed,results=results,withdrawal=revoked,roles=roles["routing"],record=digest(records))


def later(base,seed,inventory,version):
    practice = []
    for n in range(96):
        subject = ("old_a","old_b")[n%2]
        for x,y in examples(subject,f"{version}-later-{n}",8,seed):
            reserve(inventory,tuple(x))
            practice.append((subject,(x,y)))
    return follow(base,None,.1,practice)[0]


def one(base,seed,inventory,folder=None):
    stamp = digest(base)
    before = legacy(base,seed,inventory)
    groups = material(seed,VERSION)
    for group in groups:
        for pool in group.values():
            for x in pool:
                reserve(inventory,x)
    frozen = {w:prepare(base,seed,w,groups) for w in WORLDS}
    future = later(base,seed,inventory,VERSION)
    require(stamp==digest(base) and before==legacy(base,seed,set()),"old skills changed")
    result = {w:assess(base,future,seed,w,groups,frozen[w],inventory,folder) for w in WORLDS}
    require(stamp==digest(base),"assessment changed core")
    return result


def decision(worlds):
    require(set(worlds)==set(WORLDS),"missing worlds")
    comparisons = {}
    learning,choice = True,True
    for w,rows in worlds.items():
        require([r["seed"] for r in rows]==list(SEEDS),"wrong starts")
        for r in rows:
            require(set(r["results"])==set(MODES),"missing controls")
            for m,arm in r["results"].items():
                for p in ("early","after","fresh"):
                    peer11f.check_scores(arm[p])
                require(len(arm["usage"])==2 and all(type(n) is int and type(bad) is int
                        and 0<=bad<=n<=192 and (m!="solo" or n==0) for n,bad in arm["usage"]),"usage")
            peer11f.check_roles(r["roles"])
            event = r["withdrawal"]
            if event is not None:
                n = event["round"]
                require(type(n) is int and 9<=n<=24 and event["exact"] is True and
                        event["overall"][1]==event["stale"][1]==0 and
                        event["changes"]["a"][0]==event["changes"]["b"][1]==0,
                        "crossed feedback channels")
                for o in ROLES:
                    require(all(type(v) is int and 0<=v<=24-n for v in event["changes"][o]),"changed past")
                require(all(type(v) is int and 0<=v<=512 for v in event["overall"]+event["stale"]),
                        "bad withdrawal score")
        comparisons[w] = {}
        for m in MODES:
            if m=="learned":
                continue
            def used(r,k):
                return sum(n for n,_ in r["results"][k]["usage"])
            d = [used(r,"learned")-used(r,m) for r in rows]
            later_gain = sum(r["results"]["learned"]["fresh"][2]-r["results"][m]["fresh"][2]
                             for r in rows)
            pair = peer11f.compare(rows,"learned",m)
            comparisons[w][m] = dict(**pair,fresh_delta=later_gain,extra=sum(d),more=sum(x>0 for x in d))
            if m in ("solo","random","shuffled","self"):
                learning &= pair["passed"]
            if m in ("solo","random"):
                learning &= later_gain>0
            if m in ("random","shuffled","self"):
                choice &= sum(d)>0 and sum(x>0 for x in d)>=9
    return dict(comparisons=comparisons,choice_pass=choice,learning_pass=learning,
                grade_one=False,autonomous_release=False)


def aggregate(rows,source):
    groups = {w:[r[w] for r in rows] for w in WORLDS}
    return dict(protocol=VERSION,parent=source,worlds=groups,decision=decision(groups),
                costs=dict(answers=192,updates=192,solo=768,peer=960,union=1536,fits=23,ranks=736))


def run(folder):
    source = parent()
    folder.mkdir(exist_ok=True,parents=True)
    require(not any(folder.iterdir()),"empty folder required")
    rows = []
    for seed in SEEDS:
        states,_,inv = freeze(folder,seed)
        rows.append(one(states["spaced96"],seed,inv,folder))
    return aggregate(rows,source)


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--journal-dir",type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        print(encode(run(args.journal_dir or Path(tmp))))
