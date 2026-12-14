"""Owner-local group continuation, not a central semantic halting controller.

Local heads see the shared aligned group state, not private states of peers.
Any request authorizes another bounded group round. Learn only when an
individual request could change the decision with other requests held fixed.
A stopped group's diagnostic continuation is never adopted or published.
"""
import torch
from .latent_local_depth import require,pin,tensor_sha,core_pin,assess,credit

CONTRACT='local-group-continuation-v1'
LR=.35

class GroupDepthHead:
    def __init__(self,expert):
        from .adaptive_latent import AdaptiveLatentExpert
        require(type(expert) is AdaptiveLatentExpert and expert.input.weight.device.type=='cpu'
                and expert.input.weight.dtype==torch.float32,'CPU group depth core')
        self.owner=expert.id;self.core_sha256=core_pin(expert)
        self.weights=torch.zeros(3*expert.dim+2,dtype=torch.float32)
        self.revision=0;self.sha256=self.identity()

    def identity(self):
        return pin(dict(contract=CONTRACT,owner=self.owner,core_sha256=self.core_sha256,
            revision=self.revision,weights_sha256=tensor_sha(self.weights)))

    def assert_live(self,expert):
        require(self.owner==expert.id and self.core_sha256==core_pin(expert)
            and type(self.revision) is int and self.revision>=0
            and self.weights.shape==(3*expert.dim+2,) and self.weights.dtype==torch.float32
            and self.weights.device.type=='cpu' and bool(torch.isfinite(self.weights).all())
            and self.sha256==self.identity(),'exact owner-local group depth head')

def features(source,current,original,step,budget):
    def unit(v):
        x=v.reshape(-1).double()
        return (x/x.norm().clamp_min(1e-12)).float()
    x=torch.cat((unit(source),unit(current),unit(current-original),
                 torch.tensor([step/budget,1.],dtype=torch.float32)))
    return (x/x.norm()).float()

def decide(heads,active,source,current,original,step,budget):
    x=features(source,current,original,step,budget)
    local={};rows={}
    for owner in sorted(active):
        h=heads[owner];score=float(h.weights@x)
        rows[owner]=dict(request=score>0.,score=score,head_sha256=h.sha256,
            revision=h.revision,feature_sha256=tensor_sha(x))
        local[owner]=(x.clone(),h.weights.clone(),h.revision,h.sha256)
    return dict(after_round=step,state_sha256=tensor_sha(current),owners=rows,
        requesters=[k for k,v in rows.items() if v['request']]),local

def finish(experts,heads,pins,transitions,oracle,learn):
    def live():
        for e in experts:heads[e.id].assert_live(e)
        require(pins=={k:h.sha256 for k,h in heads.items()},'frozen group depth decision material')
    live();evidence=[];gradients={};updates=[]
    if oracle is not None:
        for request,local,before,after,applied in transitions:
            a,b=assess(oracle,after),assess(oracle,before)
            reward=credit(a,b);requesters=request['requesters']
            # OR scheduling: if another owner already requests, toggling
            # this owner's request cannot alter the group continuation.
            pivotal=[k for k in sorted(local) if not set(requesters)-{k}]
            evidence.append(dict(after_round=request['after_round'],stop=b,continuation=a,
                target=reward,pivotal_owners=pivotal,applied=applied,
                before_sha256=tensor_sha(before),after_sha256=tensor_sha(after)))
            if reward is not None:
                for k in pivotal:
                    x,w,rev,sha=local[k]
                    gradients.setdefault(k,[]).append((reward-float(w@x))*x)
    live()
    if learn:
        staged={}
        for k,gs in sorted(gradients.items()):
            h=heads[k];w=h.weights+LR*torch.stack(gs).mean(0)
            require(bool(torch.isfinite(w).all()),'finite group depth update')
            staged[k]=(w,h.sha256,len(gs))
        for k,(w,prior,count) in staged.items():
            h=heads[k];h.weights=w.detach().clone();h.revision+=1;h.sha256=h.identity()
            updates.append(dict(owner=k,previous=prior,revision=h.revision,sha256=h.sha256,observations=count))
    return dict(evidence=evidence,updates=updates,oracle_calls=2*len(evidence),
        all_decisions_before_oracle=True,pivotal_request_credit_only=True,
        stop_is_not_verification=True,central_semantic_assignment=False)
