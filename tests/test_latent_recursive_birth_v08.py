import copy
import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.latent_recursive_birth import birth,restore
from test_latent_group_recurrence_v08 import make

@pytest.mark.parametrize('kind,scope,role',[('private',None,None),('group',None,None),
    ('reflection','ga',None),('consent','ga','offer')])
def test_neutral_clone_and_perturbed_recursive_material(kind,scope,role):
    p=make('p');c=make('c')
    h,_=birth(p,kind=kind,operator='neutral',scope=scope,role=role)
    # Constructed donor material fixture, not a claim of learned skill.
    h.weights[-1]=.5;h.revision=2;h.sha256=h.identity()
    old=h.weights.clone();prior=h.sha256
    cs='gb' if scope else None
    opts=dict(kind=kind,scope=cs,role=role,donor=h,donor_core=p,expected_donor_sha256=prior)
    clone,cr=birth(c,operator='clone',**opts)
    assert torch.equal(clone.weights,old) and clone.revision==0 and clone.sha256!=prior
    assert cr['record']['inherited_observations']==0
    d=[0.]*h.weights.numel();d[0]=.125
    mutated,mr=birth(c,operator='perturb',delta=d,**opts)
    assert torch.equal(mutated.weights,old+torch.tensor(d)) and mutated.revision==0
    z=restore(c,mr,expected_sha256=mr['sha256'],donor=h,donor_core=p)
    assert torch.equal(z.weights,mutated.weights) and z.sha256==mutated.sha256
    z.weights.add_(1.)
    assert torch.equal(h.weights,old) and h.sha256==prior and not torch.equal(z.weights,mutated.weights)
    assert clone.weights.data_ptr()!=h.weights.data_ptr()
    with pytest.raises(ContractError,match='delta budget'):
        birth(c,operator='perturb',delta=[1.]*len(d),**opts)
    with pytest.raises(ContractError,match='compatible donor'):
        birth(c,operator='clone',**{**opts,'expected_donor_sha256':'0'*64})
    with pytest.raises(ContractError,match='exact recursive birth receipt'):
        bad=copy.deepcopy(mr);bad['record']['child_weights'][0]+=1.
        restore(c,bad,expected_sha256=mr['sha256'],donor=h,donor_core=p)
