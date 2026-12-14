import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.latent_intergroup import run
from vibeweights.latent_intergroup_learning import ConsentHead
from test_latent_group_recurrence_v08 import make
from test_latent_intergroup_v08 import group

def test_mutual_consent_learns_from_actual_receiver_removal_not_withheld_states():
    a=make('a');b=make('b',True)
    with torch.no_grad():b.gate.weight.zero_();b.gate.weight[0,1]=2.
    ga,gb=group('ga',a),group('gb',b)
    heads={'offer':ConsentHead('ga',a,'offer'),'request':ConsentHead('gb',b,'request')}
    kw=dict(session='s',episode='e',offers=[('ga','gb')],requests=[('ga','gb')],waves=2,
        max_private_steps=1,max_group_rounds=1,max_total_steps=5,consent_heads=heads)
    calls=[];hooks=[e.state.register_forward_hook(lambda *_:calls.append(1)) for e in (a,b)]
    try:
        # Deliberately constructed task: additional receiver activation harms.
        def oracle(states):
            assert len(calls)==3
            ok=float(states['gb'][0,1])==0.
            return ok,float(ok)
        with pytest.raises(ContractError,match='counterfactual preflight'):
            run([ga,gb],**{**kw,'max_total_steps':4},consent_oracle=oracle,learn_consent=True)
        assert not calls
        y,r=run([ga,gb],**kw,consent_oracle=oracle,learn_consent=True)
        c=r['consent_learning']
        assert c['decision']['mutual'] and c['evidence']['target']==-1.
        assert c['removal_control']['rounds'][0]['receipt']['active']==[]
        assert float(y['gb'][0,1])>0. and r['actual_recurrent_steps']==3
        assert {u['role'] for u in c['updates']}=={'offer','request'}
        calls.clear()
        pins={k:h.sha256 for k,h in heads.items()}
        z,q=run([ga,gb],**kw,consent_oracle=lambda _:pytest.fail('withheld state cannot be tested'),learn_consent=True)
        c=q['consent_learning']
        assert not c['decision']['mutual'] and c['evidence'] is None and c['updates']==[]
        assert q['waves'][0]['deliveries']==[] and torch.equal(z['gb'],gb.target)
        assert len(calls)==2 and {k:h.sha256 for k,h in heads.items()}==pins
        assert not q['release_authorized']
    finally:
        for h in hooks:h.remove()
