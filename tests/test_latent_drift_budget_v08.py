import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.latent_drift_budget import bound
from vibeweights.latent_intergroup import run
from vibeweights.latent_local_depth import tensor_sha
from vibeweights.latent_intergroup_learning import ConsentHead
from test_latent_group_recurrence_v08 import make
from test_latent_intergroup_v08 import group

def test_global_cumulative_cap_charges_actual_represented_state():
    g=group('ga',make('a'));kw=dict(session='s',episode='e',offers=[],requests=[],waves=4,
        max_private_steps=1,max_group_rounds=1,max_total_steps=4)
    unbounded,r=run([g],**kw)
    capped,q=run([g],**kw,max_global_fraction=.12)
    assert float((unbounded['ga']-g.target).norm())>.12
    assert float((capped['ga'].double()-g.target.double()).norm())<=.12
    assert r['actual_recurrent_steps']==q['actual_recurrent_steps']==4
    assert q['global_cumulative_norm_cap'] and not r['global_cumulative_norm_cap']
    assert any(v['drift']['ga']['clipped'] for v in q['waves'])
    assert q['final_state_sha256']['ga']==q['waves'][-1]['drift']['ga']['bounded_sha256']==tensor_sha(capped['ga'])
    with pytest.raises(ContractError,match='cumulative global drift budget'):
        run([g],**kw,max_global_fraction=0.)

def test_cap_also_applies_to_consent_removal_and_real_delivery():
    a=make('a');b=make('b',True)
    with torch.no_grad():b.gate.weight.zero_();b.gate.weight[0,1]=2.
    ga,gb=group('ga',a),group('gb',b)
    heads={'offer':ConsentHead('ga',a,'offer'),'request':ConsentHead('gb',b,'request')}
    out,r=run([ga,gb],session='s',episode='e',offers=[('ga','gb')],requests=[('ga','gb')],
        waves=2,max_private_steps=1,max_group_rounds=1,max_total_steps=5,
        max_global_fraction=.08,consent_heads=heads,
        consent_oracle=lambda states:(bool(states['gb'][0,1]>0),float(states['gb'][0,1]>0)))
    c=r['consent_learning']
    assert c['removal_drift'] is not None
    assert c['removal_drift']['bounded_sha256']==c['evidence']['removal_sha256']['gb']
    assert r['waves'][0]['deliveries'][0]['state_sha256']==r['waves'][0]['drift']['ga']['bounded_sha256']
    assert all(float((out[k].double()-g.target.double()).norm())<=.08 for k,g in [('ga',ga),('gb',gb)])
    assert not c['updates']

def test_fp32_rounding_and_zero_original():
    x=torch.tensor([[1.,0.]]);y=torch.tensor([[1.,1.]])
    z,r=bound(x,y,.1)
    assert float((z.double()-x.double()).norm())<=.1 and r['clipped']
    z,r=bound(torch.zeros_like(x),y,.1)
    assert not torch.count_nonzero(z) and r['cap']==0.
