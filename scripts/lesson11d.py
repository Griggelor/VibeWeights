"""One trusted offline classroom. The selector only sees unlabeled inputs."""
from copy import deepcopy
import json

import exchange11d
from trial_rates07 import initial as random_model, rng
from vibeweights.binding11d import OWNERS, probe, rebase, restore, seal
from vibeweights.school10 import digest, encode, require

VERSION = "pt11d-v1"
WORLDS = ("near","far")


def initial(base, seed):
    return {"a":(base["heads"]["switch"].copy(), [0.]*4),
            "b":(random_model(seed+10000)["heads"]["new"], [0.]*4)}


def pools(seed):
    r = rng(VERSION,"teach",seed)
    return [{owner:[tuple(r.uniform(-1,1) for _ in range(3))+(1.,) for _ in range(32)]
             for owner in OWNERS} for _ in range(24)]


def teach(world, owner, x):
    require(world in WORLDS and owner in OWNERS, "unknown classroom")
    a,b,c,_ = x
    score = 5*a-7*b
    if owner == "a":
        return int(score+3*c > 0)
    return int((score-2*c if world=="near" else -score+3*c) > 0)


def parents(origin, history):
    # A peer's proposal and its acceptance/rejection can affect the decision.
    # Conservatively bind both transcripts, including rejected offers.
    joint = digest([origin,history])
    return {owner:digest([joint,owner]) for owner in OWNERS}


def course(base, seed, world, mode, groups, *, at=0, fault=None, resume=None):
    """Resume only from the pre-intervention boundary. Recompute every later offer."""
    require(len(groups)==24 and world in WORLDS and mode in exchange11d.MODES, "bad course")
    require((fault is None and at==0) or (fault in ("flip","withdraw") and at in (1,9)),
            "invalid intervention")
    start = initial(base,seed)
    origin = digest([VERSION, seed, world, mode, start, groups, digest(base)])
    if resume is None:
        heads, events = start, []
    else:
        require(at!=1, "intervention precedes checkpoint")
        history, body, receipt = resume
        events = json.loads(history)
        require(len(events)==8, "wrong boundary")
        verified = restore(base, world, 8, parents(origin,events),body,receipt)
        heads = dict(zip(OWNERS,verified.pairs,strict=True))
    saved = {}
    for n in range(len(events)+1,25):
        first = True
        def teacher(owner, i, x):
            nonlocal first
            require(groups[n-1][owner][i]==x, "unexpected question")
            y = teach(world,owner,x)
            if owner=="a" and first and n==at:
                first = False
                return None if fault=="withdraw" else 1-y
            return y

        heads, event = exchange11d.advance(base,heads,groups[n-1],mode,teacher)
        events.append(event)
        if n in (8,24):
            history = parents(origin,events)
            body, receipt = seal(base,world,n,heads,history)
            verified = restore(base,world,n,history,body,receipt)
            require(encode(verified.pairs)==encode([heads[k] for k in OWNERS]), "restart mismatch")
            heads = dict(zip(OWNERS,verified.pairs,strict=True))
            saved[n] = (encode(events),body,receipt)
    require(sum(row[k]["updates"] for row in events for k in OWNERS)==384-(fault=="withdraw")
            and sum(row[k]["forwards"] for row in events for k in OWNERS)==2688,
            "wrong teaching budget")
    return dict(origin=origin, events=events, saved=saved)


def read(base, world, result, n, later=None):
    events,body,receipt = result["saved"][n]
    require(json.loads(events)==result["events"][:n], "stale transcript")
    lineage = parents(result["origin"],result["events"][:n])
    if later is not None:
        authorization = digest([receipt, digest(later), n+1])
        body, receipt = rebase(base,later,world,n,lineage,body,receipt,authorization)
        base,n = later,n+1
    verified = restore(base,world,n,lineage,body,receipt)
    return {owner:verified.view(owner,expected_owner=owner) for owner in OWNERS}


def summary(run):
    records = run["events"]
    return dict(selections=digest([{k:e[k]["indices"] for k in OWNERS} for e in records]),
                picks={k:[e[k]["pick"] for e in records] for k in OWNERS},
                forwards=sum(e[k]["forwards"] for e in records for k in OWNERS),
                updates=sum(e[k]["updates"] for e in records for k in OWNERS))


def compare(run, other):
    a,b = run["events"],other["events"]
    return {k:[sum(left[k][field]!=right[k][field] for left,right in zip(a,b,strict=True))
               for field in ("indices","pick")] for k in OWNERS}


def repair(base,seed,world,groups,clean,solo):
    """Contaminate a submitted answer, then replay both participants together."""
    args = base,seed,world
    _,body,receipt = clean["saved"][24]
    checks = probe(base,world,24,parents(clean["origin"],clean["events"]),body,receipt)
    require(len(checks)==10 and all(checks.values()), "source check failed")
    bad = course(*args,"gated",groups,at=9,fault="flip")
    prior = deepcopy(bad["saved"][8])
    require(prior==clean["saved"][8], "fault changed the past")
    fixed = course(*args,"gated",groups,resume=prior)
    withdrawn = course(*args,"gated",groups,at=9,fault="withdraw",resume=prior)
    direct = course(*args,"gated",groups,at=9,fault="withdraw")
    require(fixed["saved"][24]==clean["saved"][24] and
            withdrawn["saved"][24]==direct["saved"][24], "replay mismatch")
    early = course(*args,"gated",groups,at=1,fault="flip")
    isolated = course(*args,"solo",groups,at=1,fault="flip")
    models = {}
    changes = {}
    for key,run,n in (("early",early,1),("bad",bad,9),("withdraw",withdrawn,9),
                      ("solo_fault",isolated,1)):
        ref = solo if key=="solo_fault" else clean
        src, dst = ref["events"][n-1],run["events"][n-1]
        expect = None if key=="withdraw" else 1-src["a"]["labels"][0]
        require(src["a"]["indices"] == dst["a"]["indices"] and dst["a"]["labels"][0]==expect
                and src["b"]==dst["b"], "bad intervention or same-round leak")
        models[key] = read(base,world,run,24)
        baseline = read(base,world,ref,24)
        changed = {o:models[key][o]!=baseline[o] for o in OWNERS}
        changes[key] = dict(round_changes=compare(ref,run), parameters=changed)
        if key=="solo_fault":
            require(not changed["b"] and all(left["b"]["indices"]==right["b"]["indices"]
                    for left,right in zip(ref["events"],run["events"],strict=True)),
                    "isolated learner was affected")
    return models,dict(checks=checks, exact_correction=True, exact_withdrawal=True,
                       replayed=16, changes=changes)
