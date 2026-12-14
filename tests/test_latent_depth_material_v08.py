import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.latent_local_depth import LatentDepthHead
from vibeweights.latent_group_depth import GroupDepthHead
from vibeweights.latent_depth_material import save,load,snapshot
from vibeweights.latent_group_recurrence import recurrent_collect_latent
from test_latent_group_recurrence_v08 import make

def test_learned_depth_material_exact_independent_restore(tmp_path):
    e=make('a');x=torch.tensor([[1.,0.]])
    hs={'a':LatentDepthHead(e)};gs={'a':GroupDepthHead(e)}
    kw=dict(depth_heads=hs,group_heads=gs,max_private_steps=1,max_rounds=2,max_total_recurrent_steps=2)
    def oracle(v):
        ok=float(v[0,1])>.15
        return ok,float(ok)
    _,r=recurrent_collect_latent([e],x,x,**kw,diagnostic=True,oracle=oracle,learn=True)
    assert gs['a'].revision==1
    from vibeweights.latent_local_depth import pin
    evidence=pin(r);p=tmp_path/'heads.zip'
    digest=save(p,[e],hs,gs,session='s',scope='g',evidence_sha256=evidence)
    a,b,m=load(p,[e],expected_sha256=digest,session='s',scope='g',evidence_sha256=evidence)
    assert snapshot([e],a,b)==snapshot([e],hs,gs)
    y,t=recurrent_collect_latent([e],x,x,**kw)
    z,u=recurrent_collect_latent([e],x,x,**{**kw,'depth_heads':a,'group_heads':b})
    assert torch.equal(y,z) and t==u
    b['a'].weights.add_(1.)
    assert not torch.equal(b['a'].weights,gs['a'].weights)
    with pytest.raises(ContractError,match='scope/core'):
        load(p,[e],expected_sha256=digest,session='s',scope='other',evidence_sha256=evidence)
    with torch.no_grad():e.output.weight.add_(1.)
    with pytest.raises(ContractError,match='scope/core'):
        load(p,[e],expected_sha256=digest,session='s',scope='g',evidence_sha256=evidence)
    assert m['history_included'] is False and m['admission'] is False
