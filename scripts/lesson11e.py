"""PT11E. Two independent question policies with paired local learning paths."""
from copy import deepcopy
import math

from lesson11d import initial, OWNERS
from trial_partial11d import update, circle
from trial_rates07 import rng
from trial_school10 import probability
from vibeweights.benefit11e import score, use_peer
from vibeweights.challenge11e import choose, confirm, propose
from vibeweights.guard11e import seal, restore
from vibeweights.local11c import local
from vibeweights.school10 import digest, require

VERSION = "pt11e-v1"
WORLDS = ("near","far","unrelated","gap","slit","inner")
SEEDS = tuple(range(801,817))


def offset(seed):
    return rng(VERSION,"offset",seed).uniform(.03,.23)


def teacher(seed,world):
    """Only the simulator can request ground truth. The policy sees answers."""
    require(world in WORLDS,"unknown world")
    angle = offset(seed) + (math.pi/8 if world=="gap" else math.pi/16)
    width = math.pi/16 if world=="gap" else math.pi/40
    def answer(o,x):
        require(o in OWNERS and len(x)==4 and x[3]==1, "invalid question")
        a,b,c,_ = x
        if o=="a":
            return int(5*a-7*b+3*c>0)
        if world=="far":
            return int(-5*a+7*b+3*c>0)
        if world=="unrelated":
            return int(a+b-c>0)
        y = int(5*a-7*b-2*c>0)
        if c==0:
            radius = math.hypot(a,b)
            if world=="inner":
                return y ^ int(radius<.5)
            if world in ("gap","slit"):
                return y ^ int(a*math.cos(angle)+b*math.sin(angle)>radius*math.cos(width))
        return y
    return answer


def raw(r):
    return tuple(r.uniform(-1,1) for _ in range(3))+(1.,)


def menus(seed,key,n):
    r = rng(VERSION,key,seed)
    return [{o:[raw(r) for _ in range(32)] for o in OWNERS} for _ in range(n)]


def plane(x,axis):
    return x[:axis]+(0.,)+x[axis+1:]


def material(seed):
    r = rng(VERSION,"shuffle",seed)
    initial_rows,candidates = [],[]
    for axis in range(3):
        points = [circle(axis,offset(seed)+j*math.pi/32) for j in range(64)]
        initial_rows.append(points[::8])
        options = [x for i,x in enumerate(points) if i%8]
        r.shuffle(options)
        candidates.append(options)
    return initial_rows,candidates,menus(seed,"menu",20)


def ask_both(base,heads,points,ask,remove=False):
    pairs = [(None if remove and i==0 else ask("a",x),ask("b",x))
             for i,x in enumerate(points)]
    for j,o in enumerate(OWNERS):
        heads[o] = update(base,heads[o],[(x,ys[j]) for x,ys in zip(points,pairs,strict=True)
                                          if ys[j] is not None])
    return pairs


def calibrate(base,seed,context,groups,ask):
    heads = initial(base,seed)
    history = []
    for group in groups:
        history.append(dict(points=group,answers=ask_both(base,heads,group,ask)))
    proposal = propose([item["answers"] for item in history])
    return history,seal(base,context,3,heads,history),proposal


def challenge(base,context,saved,options,ask,random=False,remove=False):
    history,proof,proposal = saved
    heads = restore(base,context,3,history,*proof)
    # Derive the proposal again. A cached grant is not evidence.
    require(proposal==propose([item["answers"] for item in history]),"changed proposal")
    axis = 2 if proposal is None else proposal[0]
    pool = options[axis]
    seen = history[axis]["points"]
    indices = list(range(8)) if random else choose([x[:3] for x in seen],
                                                  [x[:3] for x in pool],8)
    points = [pool[i] for i in indices]
    pairs = ask_both(base,heads,points,ask,remove)
    relation = confirm(proposal,pairs)
    event = dict(points=points,answers=pairs,proposed=proposal,confirmed=relation)
    return heads,history+[event],relation,indices


def forecasts(base,pair,points):
    view = local(base,*pair)
    return [probability(view,"switch",x) for x in points]


def select(base,pair,rows,relation):
    require(len(rows)==32, "wrong menu size")
    groups = [(rows,8)] if relation is None else [
        ([plane(x,relation[0]) for x in rows[:8]],2),(rows[8:],6)]
    chosen,values = [],[]
    for points,n in groups:
        probs = forecasts(base,pair,points)
        order = sorted(range(len(points)),key=lambda i:abs(probs[i]-.5))
        for i in sorted(order[:n]):
            chosen.append(points[i])
            values.append(probs[i])
    return chosen,values


def free_start(base,seed,groups,ask):
    heads = initial(base,seed)
    for group in groups:
        questions = {o:select(base,heads[o],group[o],None)[0] for o in OWNERS}
        for o in OWNERS:
            heads[o] = update(base,heads[o],[(x,ask(o,x)) for x in questions[o]])
    return heads


def train(base,start,groups,relation,ask,fixed=None):
    """Own state selects for both paths. Peer state can never choose new questions."""
    own,peer = deepcopy(start),deepcopy(start)
    gains = {o:[] for o in OWNERS}
    history,sent,events = [],[],[]
    require(len(groups)==20 and (fixed is None or (relation is None and len(fixed)==20)),
            "wrong teaching plan")
    for n,group in enumerate(groups):
        batch,prior,alternate = {},{},{}
        for o in OWNERS:
            if fixed is None:
                batch[o],prior[o] = select(base,own[o],group[o],relation)
            else:
                batch[o] = fixed[n][o]
                prior[o] = forecasts(base,own[o],batch[o])
            alternate[o] = forecasts(base,peer[o],batch[o]) if relation else prior[o]
        history.append(batch)
        labels = {o:[ask(o,x) for x in batch[o]] for o in OWNERS}
        transfers = {}
        for o,other in (("a","b"),("b","a")):
            gains[o].append(score(prior[o],alternate[o],labels[o]))
            mine = list(zip(batch[o],labels[o],strict=True))
            repeat = [v for v in mine[:2] for _ in range(2)]+mine[2:]
            own[o] = update(base,own[o],repeat)
            if relation is None:
                peer[o] = own[o]
                continue
            axis,inverse = relation
            incoming = [(x,y^int(inverse)) for x,y in
                        zip(batch[other][:2],labels[other][:2],strict=True)]
            require(all(x[axis]==0 for x,_ in incoming), "outside nominated plane")
            sent.extend((o,x,y) for x,y in incoming)
            transfers[o] = incoming
            mixed = [v for z in zip(mine[:2],incoming,strict=True) for v in z]+mine[2:]
            peer[o] = update(base,peer[o],mixed)
        events.append(dict(batch=batch,labels=labels,transfers=transfers,
                           gain={o:gains[o][-1] for o in OWNERS}))
    use = {o:use_peer(gains[o]) for o in OWNERS}
    utility = {o:peer[o] if use[o] else own[o] for o in OWNERS}
    require(len(sent)==(80 if relation else 0),"wrong transfer count")
    return dict(heads=dict(own=own,peer=peer,utility=utility),history=history,
                events=events,sent=sent,scores=gains,use=use)


def checkpoint(base,context,history,result):
    transcript = history+result["events"]
    heads = result["heads"]["utility"]
    proof = seal(base,context,24,heads,transcript)
    restored = restore(base,context,24,transcript,*proof)
    require(digest(heads)==digest(restored), "checkpoint mismatch")
    return transcript,proof
