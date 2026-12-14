import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.latent_local_depth import LatentDepthHead
from vibeweights.latent_group_depth import GroupDepthHead
from vibeweights.latent_intergroup import Group,run
from test_latent_group_recurrence_v08 import make

def group(k,e,space='aligned-v1'):
    x=torch.tensor([[1.,0.]])
    return Group(k,space,(e,),{e.id:LatentDepthHead(e)},{e.id:GroupDepthHead(e)},x,x.clone())

def test_mutual_scoped_latent_transfer_changes_next_wave_activation():
    a=make('a');b=make('b',True)
    with torch.no_grad():
        b.gate.weight.zero_();b.gate.weight[0,1]=2.
    ga,gb=group('ga',a),group('gb',b)
    kw=dict(session='s',episode='e',waves=2,max_private_steps=1,max_group_rounds=1,max_total_steps=4)
    out,r=run([ga,gb],offers=[('ga','gb')],requests=[('ga','gb')],**kw)
    assert r['waves'][0]['groups']['gb']['rounds'][0]['receipt']['active']==[]
    assert r['waves'][1]['groups']['gb']['rounds'][0]['receipt']['active']==['b']
    assert float(out['gb'][0,1])>0 and r['actual_recurrent_steps']==3
    assert [v['action'] for v in r['waves'][0]['workspace']['events']]==['REQUEST','OFFER','GRANT','CONSUME']
    assert not r['release_authorized'] and r['token_generation_calls']==0
    no,q=run([gb,ga],offers=[('ga','gb')],requests=[],**kw)
    assert q['mutual_links']==[] and q['waves'][0]['deliveries']==[]
    assert torch.equal(no['gb'],gb.target) and q['actual_recurrent_steps']==2
    with pytest.raises(ContractError,match='explicit alignment'):
        run([ga,group('gb',b,'different')],offers=[('ga','gb')],requests=[('ga','gb')],**kw)
    with pytest.raises(ContractError,match='preflight budget'):
        run([ga,gb],offers=[],requests=[],**{**kw,'max_total_steps':3})
