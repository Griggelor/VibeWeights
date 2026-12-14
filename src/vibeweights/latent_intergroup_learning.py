"""Two independent endpoint policies on one authorized aligned link.
No group ranking or knowledge of a withheld peer state. Only actual mutual
transfer earns a causal comparison, by recomputing the receiver's next
wave without that transfer at matched policy and budget.
"""
import torch
from .latent_local_depth import require,pin,tensor_sha,credit
from .latent_group_depth import GroupDepthHead,features
from .latent_global_reflection import assess

CONTRACT='local-intergroup-consent-v1'
LR=.35

class ConsentHead(GroupDepthHead):
    def __init__(self,group,expert,role):
        from .environment import identifier
        self.group=identifier(group)
        require(role in ('offer','request'),'local consent role')
        self.role=role
        super().__init__(expert)

    def identity(self):
        return pin(dict(contract=CONTRACT,group=self.group,owner=self.owner,role=self.role,
            core_sha256=self.core_sha256,revision=self.revision,weights_sha256=tensor_sha(self.weights)))

def validate(groups,link,heads):
    require(type(heads) is dict and set(heads)=={'offer','request'},'independent consent endpoints')
    pins={}
    for role,k in zip(('offer','request'),link,strict=True):
        h=heads[role];e=groups[k].experts[0]
        require(type(h) is ConsentHead and h.group==k and h.role==role,'exact consent endpoint scope')
        h.assert_live(e);pins[role]=h.sha256
    require(heads['offer'] is not heads['request'],'independent consent material')
    return pins

def decide(groups,link,heads,sources,states,*,session,episode,explore):
    rows={};local={}
    for role,k in zip(('offer','request'),link,strict=True):
        h=heads[role];x=features(sources[k],states[k],groups[k].target,1,2)
        score=float(h.weights@x)
        shot=bool(explore and int(pin([CONTRACT,session,episode,k,h.owner,role])[:8],16)%4==0)
        rows[role]=dict(group=k,owner=h.owner,score=score,consent=score>=0. or shot,
            exploration_shot=shot,feature_sha256=tensor_sha(x),revision=h.revision,head_sha256=h.sha256)
        local[role]=(x.clone(),h.weights.clone())
    return dict(endpoints=rows,mutual=all(v['consent'] for v in rows.values()),
        local_views_only=True),local

def finish(groups,link,heads,pins,choice,local,actual,alternative,oracle,learn):
    require(validate(groups,link,heads)==pins,'frozen consent material')
    evidence=None;updates=[]
    if alternative is not None:
        require(choice['mutual'] and oracle is not None,'actual consent removal comparison')
        yes,no=assess(oracle,actual),assess(oracle,alternative)
        reward=credit(yes,no)
        evidence=dict(with_transfer=yes,without_transfer=no,target=reward,
            actual_sha256={k:tensor_sha(v) for k,v in sorted(actual.items())},
            removal_sha256={k:tensor_sha(v) for k,v in sorted(alternative.items())},
            receiver_recomputed=True,other_groups_fixed=True)
    require(validate(groups,link,heads)==pins,'frozen consent material')
    if learn and evidence is not None and evidence['target'] is not None:
        staged={}
        for role,(x,w) in local.items():
            new=w+LR*(evidence['target']-float(w@x))*x
            require(bool(torch.isfinite(new).all()),'finite consent update')
            staged[role]=new
        for role,new in sorted(staged.items()):
            h=heads[role];prior=h.sha256
            h.weights=new.detach().clone();h.revision+=1;h.sha256=h.identity()
            updates.append(dict(role=role,owner=h.owner,group=h.group,previous=prior,
                revision=h.revision,sha256=h.sha256,target=evidence['target']))
    return dict(evidence=evidence,updates=updates,oracle_calls=0 if evidence is None else 2,
        withheld_credit=False,withheld_state_exposed=False,all_decisions_before_oracle=True,
        global_ranking=False,semantic_generalization_proven=False,release_authorized=False)
