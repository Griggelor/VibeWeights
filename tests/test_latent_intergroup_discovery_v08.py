import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.latent_intergroup import run
from vibeweights.latent_intergroup_learning import ConsentHead
from test_latent_group_recurrence_v08 import make
from test_latent_intergroup_v08 import group

def endpoints(g,offer,request):
    out={role:ConsentHead(g.id,g.experts[0],role) for role in ('offer','request')}
    for role,score in [('offer',offer),('request',request)]:
        h=out[role];h.weights[-1]=score;h.sha256=h.identity()
    return out

def test_local_discovery_without_directed_links_and_incompatible_space():
    a,b,c=make('a'),make('b',True),make('c')
    with torch.no_grad():b.gate.weight.zero_();b.gate.weight[0,1]=2.
    ga,gb,gc=group('ga',a),group('gb',b),group('gc',c,'other-space')
    hs={'ga':endpoints(ga,1.,-1.),'gb':endpoints(gb,-1.,1.),'gc':endpoints(gc,1.,-1.)}
    kw=dict(session='s',episode='e',offers=[],requests=[],waves=2,
        max_private_steps=1,max_group_rounds=1,max_total_steps=6,discovery_heads=hs)
    y,r=run([ga,gb,gc],**kw)
    assert r['discovered_links']==[['ga','gb']] and r['offers']==r['requests']==[]
    d=r['discovery']['waves'][0]
    assert set(d['public_offers'])=={'ga','gc'} and set(d['public_requests'])=={'gb'}
    assert d['local_choices']['gb']==dict(compatible_offers=['ga'],chosen='ga')
    assert len(r['waves'][0]['deliveries'])==1 and float(y['gb'][0,1])>0.
    z,q=run([gc,gb,ga],**kw)
    assert q==r and all(torch.equal(y[k],z[k]) for k in y)
    h=hs['ga']['offer'];h.weights[-1]=-1.;h.sha256=h.identity()
    z,q=run([ga,gb,gc],**kw)
    assert q['discovered_links']==[] and q['waves'][0]['deliveries']==[]
    assert torch.equal(z['gb'],gb.target)
    with pytest.raises(ContractError,match='isolated local discovery'):
        run([ga,gb,gc],**{**kw,'offers':[('ga','gb')],'requests':[('ga','gb')]})
