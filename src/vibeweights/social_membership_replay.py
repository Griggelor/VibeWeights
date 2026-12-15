"""Bounded replay of the existing voluntary membership protocol.

No new selection policy: fixed population, normal recall, ordinary seeded
practice shots, no exclusions or all-active overrides. Frozen episodes
cannot use shots. This checks chronology, not usefulness of the choices.
"""
import random
from .dialogue_learning import require
from .social_learning import SELF_THRESHOLD,INVITE_THRESHOLD,ACCEPT_THRESHOLD
from .coalition import Op

def replay(rec,owners,states,x,request,*,all_active=False):
    require(type(all_active) is bool,'explicit membership control flag')
    require(type(request) is dict and set(request)=={'shots','seed'}
        and type(request['shots']) is int and 0<=request['shots']<=2
        and type(request['seed']) is int and 0<=request['seed']<2**63,
        'explicit bounded membership request')
    shots=request['shots'];seed=request['seed']
    scores={o:float(states[o,''][0]@x) for o in owners}
    members={o for o in owners if all_active or scores[o]>SELF_THRESHOLD}
    initial=sorted(members);events=[];attempted=set()
    def emit(kind,owner,peer=None):
        events.append(dict(kind=kind.name,owner=owner,peer=peer))
    for o in initial:emit(Op.JOIN,o)
    # Identical local recall ordering for the two-owner fixed population.
    while len(attempted)<128:
        before=set(members)
        for o in sorted(before):
            for p in owners:
                if p==o or p in members or (o,p) in attempted or states[o,p][1]==0:continue
                if float(states[o,p][0]@x)<=INVITE_THRESHOLD:continue
                attempted.add((o,p));emit(Op.INVITE,o,p)
                if scores[p]>=ACCEPT_THRESHOLD:
                    members.add(p);emit(Op.JOIN,p,o)
        if before==members:break
    available=sorted(set(owners)-members)
    selected=random.Random(seed).sample(available,min(shots,len(available),32-len(members)))
    for o in selected:emit(Op.SHOT,o);members.add(o)
    group=sorted(members)
    require(rec['scores']==scores and rec['self_activated']==initial
        and rec['shot_ids']==selected and rec['members']==group,
        'exact voluntary membership and seeded shots')
    for o in group:emit(Op.PROBE if o in selected else Op.PROPOSE,o)
    nt=rec['native_text'];public=nt['communication']['published']
    for o in public:emit(Op.LOOP,o)
    require(rec['events']==events,'exact voluntary membership event chronology')
    require(nt['joint_social']['preflight_native_calls']=={0:0,1:2,2:6}[len(group)],
        'exact voluntary preflight work')
    return dict(self_activated=len(initial),invitations=sum(e['kind']==Op.INVITE.name for e in events),
        accepted_invitations=sum(e['kind']==Op.JOIN.name and e['peer'] is not None for e in events),
        shots=len(selected),members=len(group),public=len(public))
