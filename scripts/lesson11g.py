"""One bounded PT11G classroom. Keep the assessment and the teacher separate."""
from math import fsum

from lesson11d import initial
from lesson11e import forecasts
from lesson11f import ROLES, PAIRS, exchange
from trial_joint11d import reserve
from trial_partial11d import update
from trial_rates07 import rng
from vibeweights import guard11e, progress11g as policy, scene11g as scene
from vibeweights.school10 import digest, require

VERSION = "pt11g-v1"
SETTINGS = ("shared","split","switch")
MODES = (*policy.SOURCES, "cycle", "progress", "reverse")


def material(seed, setting, inventory, version=VERSION):
    """Only the host knows how observation menus and outages were generated."""
    require(setting in SETTINGS,"unknown classroom")
    menus, tests, slots = (rng(version, key, seed) for key in ("menu","probe","outage"))
    orders, rows = {}, []
    seen = inventory.copy()
    for o in ROLES:
        order = list(policy.SOURCES)
        rng(version, "order", seed, o).shuffle(order)
        orders[o] = tuple(order)
    for n in range(1,25):
        axes = (2,2) if setting=="shared" else (2,1)
        if setting=="switch" and n>12:
            axes = axes[::-1]
        pools = {o:[scene.draw(menus,axis) for _ in range(32)]
                 for o,axis in zip(ROLES, axes, strict=True)}
        probes = {o:[scene.draw(tests) for _ in range(2)] for o in ROLES}
        outage = {o:slots.randrange(6) for o in ROLES}
        for group in (pools,probes):
            for x in group["a"]+group["b"]:
                reserve(seen,x)
        rows.append((pools,probes,outage))
    return rows,orders,seen


def channel(pools, stamp, n):
    axes = {o:scene.missing(pools[o]) for o in ROLES}
    offers = {o:scene.offer(pools[o],axes[peer]) for o,peer in PAIRS}
    incoming,_ = exchange(digest([stamp,axes]),n,pools,offers)
    return axes,offers,incoming


def decide(base, head, mode, order, past, own, incoming, axis, block):
    source = policy.select(mode,past,order)
    extra = incoming if source in ("mix","peer") else []
    candidates = scene.candidates(source,own,extra,axis)
    if source in ("mix","make") and axis is not None:
        block.update(candidates)
    p = forecasts(base,head,own)
    q = p if source=="own" else forecasts(base,head,candidates)
    points = scene.choose(source,own,extra,axis,p,q)
    return source,policy.estimate(past,source),points


def teach(base, head, event, probe, outage, ask, o, n, remove):
    """Six paid attempts, including rejections. Never train on a progress check."""
    def answer(kind,i,x):
        if (n,o,kind,i)==remove or not scene.feasible(x) or (kind=="train" and i==outage):
            return None
        y = ask(o,x)
        require(type(y) is int and y in (0,1),"invalid confirmation")
        return y

    points = event["points"]
    require(len(points)==len(set(points))==6 and len(probe)==2 and
            set(points).isdisjoint(probe) and all(map(scene.feasible,probe)), "invalid lesson")
    event["labels"] = [answer("train",i,x) for i,x in enumerate(points)]
    pairs = zip(points,event["labels"],strict=True)
    revised = update(base,head,[(x,y) for x,y in pairs if y is not None])
    before, after = forecasts(base,head,probe), forecasts(base,revised,probe)
    evidence = [answer("probe",i,x) for i,x in enumerate(probe)]
    event["probe"] = evidence
    event["gain"] = None if None in evidence else policy.gain(before,after,evidence)
    return revised


def course(base,seed,origin,mode,material,ask,*,resume=None,remove=None,selector=decide,review=None):
    rows,orders,_ = material
    require(len(rows)==24, "wrong duration")
    token = digest([origin,mode])
    if resume is None:
        heads,events = initial(base,seed),[]
    else:
        prefix,proof = resume
        heads = guard11e.restore(base,token,8,prefix,*proof)
        events = prefix.copy()
    past = {o:[(e[o]["source"],e[o]["gain"]) for e in events] for o in ROLES}
    checkpoint = resume
    states = [heads]
    blocked = set()
    stamp = digest([token,[]])
    for e in events:
        stamp = digest([stamp,e])
    for n in range(len(events)+1,25):
        pools,probes,outage = rows[n-1]
        axes,offers,incoming = channel(pools,stamp,n)
        event = {}
        for o in ROLES:
            s,v,xs = selector(base,heads[o],mode,orders[o],past[o],pools[o],
                              incoming[o],axes[o],blocked)
            event[o] = dict(axis=axes[o],offer=offers[o],source=s,estimate=v,points=xs)
        previous = heads
        heads = {o:teach(base,heads[o],event[o],probes[o],outage[o],ask,o,n,remove)
                 for o in ROLES}
        for o in ROLES:
            if review is not None:
                # The review sees only this learner's paid checks through this round.
                pairs = [(row[1][o],e[o]["probe"]) for row,e in
                         zip(rows[:n],events+[event],strict=True)]
                event[o]["gain"] = review(base,previous[o],heads[o],pairs,mode)
            past[o].append((event[o]["source"],event[o]["gain"]))
        events.append(event)
        states.append(heads)
        stamp = digest([stamp,event])
        if n==8:
            checkpoint = (events.copy(),guard11e.seal(base,token,n,heads,events))
    proof = guard11e.seal(base,token,24,heads,events)
    return dict(origin=token,events=events,heads=heads,checkpoint=checkpoint,proof=proof,
                states=states,blocked=blocked)


def cost(events,rows):
    updates = invalid = outage = 0
    for event,(_,_,slots) in zip(events,rows,strict=True):
        for o,item in event.items():
            require(len(item["labels"])==6 and len(item["probe"])==2 and
                    None not in item["probe"] and ("passes" in item or item["gain"] is not None),"missing evidence")
            for j,(x,y) in enumerate(zip(item["points"],item["labels"],strict=True)):
                valid = scene.feasible(x)
                require((y is not None)==(valid and j!=slots[o]),"incorrect charge")
                updates += y is not None
                invalid += not valid
                outage += valid and j==slots[o]
    return [updates,outage,invalid]


def diagnose(base,seed,run,ask,seen,version=VERSION,alternatives=None):
    """Separate offline panels. These calls must never enter the policy history."""
    r = rng(version,"audit",seed)
    results = {o:[0]*7 for o in ROLES}
    past = {o:[] for o in ROLES}
    for n,event in enumerate(run["events"],1):
        for o in ROLES:
            panel = [scene.draw(r) for _ in range(64)]
            for x in panel:
                reserve(seen,x)
            before,after = [forecasts(base,run["states"][k][o],panel) for k in (n-1,n)]
            truth = [ask(o,x) for x in panel]
            actual = fsum((p-y)**2-(q-y)**2
                          for p,q,y in zip(before,after,truth,strict=True))/len(panel)
            if alternatives is not None:
                alternatives(n,o,actual)
            m = event[o]["gain"]
            log = results[o]
            log[0] += actual*m>0
            log[1] += actual*m<0
            log[2] += (m-actual)**2
            log[3] += actual**2
            if n>=6:
                window = past[o][-8:]
                pooled = fsum(window)/(len(window)+1)
                log[4] += (event[o]["estimate"]-actual)**2
                log[5] += (pooled-actual)**2
                log[6] += actual**2
            past[o].append(m)
    return results
