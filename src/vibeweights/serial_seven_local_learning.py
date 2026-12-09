"""Local recruitment and bounded FP32 activation learning for dev234.

No payload, task label, semantic router or owner-specific competence mapping
is supplied to selection. Only numeric perception and local head values.
"""
import math,random
import torch
from .qwen3_fragments import _hash
from .social_serial import require

SELF_THRESHOLD=.35
INVITE_THRESHOLD=.2
ACCEPT_THRESHOLD=-.1
STEP="serial-seven-experimental-activation-step-v1"

def select(heads,z,eligible,*,seed,explore):
    ids=tuple(sorted(eligible))
    require(len(ids)==len(set(ids))==7 and type(seed) is int and 0<=seed<2**63
            and type(explore) is bool and len(z)==32 and sum(z)==1.
            and all(v in (0.,1.) for v in z)
            and set(heads)=={(o,p) for o in ids for p in ["",*sorted(set(ids)-{o})]},
            "seven selection exact local topology")
    x=torch.tensor(z,dtype=torch.float32)
    def score(key):
        w=heads[key][0]
        require(len(w)==32 and all(math.isfinite(v) for v in w),"seven finite local head")
        return float(torch.tensor(w,dtype=torch.float32)@x)
    scores={o:score((o,"")) for o in ids}
    initial=tuple(o for o in ids if scores[o]>SELF_THRESHOLD);members=set(initial)
    invitations=[];attempted=set()
    # Existing local recall thresholds; recipients independently accept.
    for _ in range(7):
        before=set(members)
        for o in sorted(before):
            for p in ids:
                if p in members or (o,p) in attempted or score((o,p))<=INVITE_THRESHOLD:continue
                attempted.add((o,p));accept=scores[p]>=ACCEPT_THRESHOLD
                invitations.append({"owner":o,"peer":p,"accepted":accept})
                if accept:members.add(p)
        if members==before:break
    require(len(invitations)<=42,"seven bounded local invitations")
    natural=tuple(sorted(members));available=sorted(set(ids)-members)
    shot=random.Random(seed).sample(available,1) if explore and available else []
    members.update(shot)
    return {"scores":scores,"self_activated":list(initial),"natural_members":list(natural),
            "invitations":invitations,"shot_ids":shot,"members":sorted(members)}

def step(current,z,reward,*,episode,owner,previous_sha256):
    w,rev,pin,origin=current
    require(type(rev) is int and rev>=0 and len(w)==32 and len(z)==32
            and all(v in (0.,1.) for v in z) and sum(z)==1.
            and type(reward) in (float,int) and reward in (-1.,0.,1.),
            "seven bounded local activation step")
    x=torch.tensor(z,dtype=torch.float32);old=torch.tensor(w,dtype=torch.float32)
    before=float(old@x);new=old+.15*(reward-before)*x
    require(torch.isfinite(new).all(),"seven finite activation step")
    record={"contract":STEP,"episode":episode,"owner":owner,"peer":"","revision":rev+1,
            "previous_sha256":pin,"previous_experiment_sha256":previous_sha256,"previous_origin":origin,
            "base_weights_sha256":_hash(list(w)),"impulse_sha256":_hash(z),"reward":float(reward),
            "lr":.15,"before":before,"after":float(new@x),"weights":new.tolist()}
    h=_hash(record)
    return (tuple(new.tolist()),rev+1,h,STEP),{"record":record,"sha256":h}
