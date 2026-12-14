"""Local global-reflection requests, not a central cognitive router.

Each owner sees only its own group's shared state and currently received
source. A request can initiate another bounded intergroup wave. The
independent diagnostic verifier receives cloned group-state alternatives
only after recurrence; no global semantic release or answer synthesis.
"""
import math
import torch
from .environment import identifier
from .latent_local_depth import require,pin,tensor_sha,credit
from .latent_group_depth import GroupDepthHead,features

CONTRACT='local-global-reflection-v1'
LR=.35

class ReflectionHead(GroupDepthHead):
    def __init__(self,group,expert):
        self.group=identifier(group)
        super().__init__(expert)

    def identity(self):
        return pin(dict(contract=CONTRACT,group=self.group,owner=self.owner,core_sha256=self.core_sha256,
            revision=self.revision,weights_sha256=tensor_sha(self.weights)))

def validate(groups,heads):
    require(type(heads) is dict and set(heads)==set(groups),'exact reflection groups')
    pins={}
    for k,g in sorted(groups.items()):
        h=heads[k]
        require(type(h) is dict and set(h)=={e.id for e in g.experts},'exact reflection owners')
        for e in g.experts:
            v=h[e.id]
            require(type(v) is ReflectionHead and v.group==k,'scoped local reflection head')
            v.assert_live(e);pins[(k,e.id)]=v.sha256
    return pins

def decide(groups,heads,sources,states,results,wave,budget):
    rows=[];local={}
    for k,g in sorted(groups.items()):
        rounds=results[k]['rounds']
        active=rounds[-1]['receipt']['active'] if rounds else []
        x=features(sources[k],states[k],g.target,wave,budget)
        for owner in sorted(active):
            h=heads[k][owner];score=float(h.weights@x)
            rows.append(dict(group=k,owner=owner,request=score>0.,score=score,revision=h.revision,
                head_sha256=h.sha256,feature_sha256=tensor_sha(x)))
            local[(k,owner)]=(x.clone(),h.weights.clone())
    return dict(after_wave=wave,owners=rows,requesters=[[v['group'],v['owner']] for v in rows if v['request']],
        group_state_sha256={k:tensor_sha(v) for k,v in sorted(states.items())}),local

def assess(oracle,states):
    value=oracle({k:v.detach().clone() for k,v in sorted(states.items())})
    require(type(value) is tuple and len(value)==2 and type(value[0]) is bool
        and type(value[1]) in (int,float) and math.isfinite(value[1]) and -1<=value[1]<=1,
        'bounded independent reflection assessment')
    return dict(verified=value[0],utility=float(value[1]))

def finish(groups,heads,pins,transitions,oracle,learn):
    require(validate(groups,heads)==pins,'frozen global reflection material')
    evidence=[];gradients={};updates=[]
    if oracle is not None:
        for req,local,before,after,applied in transitions:
            a,b=assess(oracle,after),assess(oracle,before)
            reward=credit(a,b);requesters={tuple(v) for v in req['requesters']}
            pivotal=[k for k in sorted(local) if not requesters-{k}]
            evidence.append(dict(after_wave=req['after_wave'],stop=b,continuation=a,target=reward,applied=applied,
                pivotal_owners=[list(v) for v in pivotal],
                before_sha256={k:tensor_sha(v) for k,v in sorted(before.items())},
                after_sha256={k:tensor_sha(v) for k,v in sorted(after.items())}))
            if reward is not None:
                for k in pivotal:
                    x,w=local[k];gradients.setdefault(k,[]).append((reward-float(w@x))*x)
    require(validate(groups,heads)==pins,'frozen global reflection material')
    if learn:
        staged={}
        for (g,o),gs in sorted(gradients.items()):
            h=heads[g][o];w=h.weights+LR*torch.stack(gs).mean(0)
            require(bool(torch.isfinite(w).all()),'finite reflection update')
            staged[(g,o)]=(w,h.sha256,len(gs))
        for (g,o),(w,prior,count) in staged.items():
            h=heads[g][o];h.weights=w.detach().clone();h.revision+=1;h.sha256=h.identity()
            updates.append(dict(group=g,owner=o,previous=prior,revision=h.revision,sha256=h.sha256,observations=count))
    return dict(evidence=evidence,updates=updates,oracle_calls=2*len(evidence),
        local_group_views_only=True,all_decisions_before_oracle=True,pivotal_request_credit_only=True,
        global_stop_is_not_verification=True,central_semantic_assignment=False,release_authorized=False)
