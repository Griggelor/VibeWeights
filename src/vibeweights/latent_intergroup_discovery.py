"""Local group discovery using frozen endpoint heads and typed metadata.

Host explicitly opts participating groups into one discovery scope. No
directed links, hidden peer states or global task scores are supplied.
Each receiver resolves compatible public offers with deterministic local
exploration order, not a learned peer-ranking model. Existing workspace
performs every actual transport.
"""
import torch
from .latent_local_depth import require,pin,tensor_sha
from .latent_group_depth import features
from .latent_intergroup_learning import ConsentHead

CONTRACT='local-typed-intergroup-discovery-v1'

def validate(groups,heads):
    require(type(heads) is dict and set(heads)==set(groups),'exact local discovery groups')
    pins={};objects=set()
    for k,g in sorted(groups.items()):
        h=heads[k]
        require(type(h) is dict and set(h)=={'offer','request'} and len(g.experts)==1,
                'independent local discovery endpoints')
        pins[k]={}
        for role,v in sorted(h.items()):
            require(type(v) is ConsentHead and v.group==k and v.role==role and id(v) not in objects,
                    'exact local discovery endpoint scope')
            objects.add(id(v));v.assert_live(g.experts[0]);pins[k][role]=v.sha256
    return pins

def choose(groups,heads,sources,states,*,session,episode,wave,budget):
    rows={};offers={};requests={}
    for k,g in sorted(groups.items()):
        x=features(sources[k],states[k],g.target,wave,budget)
        row={}
        for role,h in sorted(heads[k].items()):
            score=float(h.weights@x)
            row[role]=dict(consent=score>=0.,score=score,feature_sha256=tensor_sha(x),
                head_sha256=h.sha256,revision=h.revision)
            if score>=0.:
                (offers if role=='offer' else requests)[k]=dict(space=g.space,width=g.source.shape[1])
        rows[k]=row
    selected=[];choices={}
    for receiver,need in sorted(requests.items()):
        # Only public type metadata, not content, reward or another group's
        # decision score. A local deterministic exploration order for ties.
        eligible=[k for k,v in offers.items() if k!=receiver and v==need]
        order=sorted(eligible,key=lambda k:(pin([CONTRACT,session,episode,wave,receiver,k]),k))
        choices[receiver]=dict(compatible_offers=sorted(eligible),chosen=order[0] if order else None)
        if order:selected.append((order[0],receiver))
    return sorted(selected),dict(wave=wave,decisions=rows,public_offers=offers,public_requests=requests,
        local_choices=choices,links=[list(v) for v in sorted(selected)],local_exploration_order=True,
        globally_ranked=False,all_intents_before_transfer=True)
