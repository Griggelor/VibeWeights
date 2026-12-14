"""End-to-end numerical fixture for independently learned loop depths.

No native language or generalization claim: deliberately constructed small
GRUs and explicit compatible group consent exercise the existing chain.
"""
import torch
from vibeweights.latent_local_depth import LatentDepthHead,pin
from vibeweights.latent_group_depth import GroupDepthHead
from vibeweights.latent_global_reflection import ReflectionHead
from vibeweights.latent_group_recurrence import recurrent_collect_latent
from vibeweights.latent_intergroup import Group,run
from vibeweights.latent_depth_material import save,load
from test_latent_group_recurrence_v08 import make
from test_latent_intergroup_v08 import group

def test_nested_learned_private_group_and_global_depth(tmp_path):
    a=make('a');b=make('b',True)
    with torch.no_grad():b.gate.weight.zero_();b.gate.weight[0,1]=2.
    x=torch.tensor([[1.,0.]])
    ph=LatentDepthHead(a);gh=GroupDepthHead(a)
    def threshold(v,t):
        ok=float(v[0,1])>t
        return ok,float(ok)
    delta,p=a.adaptive_residual(x,x,ph,max_steps=2,diagnostic=True,
        oracle=lambda v:threshold(v,.12),learn=True)
    assert float(delta[0,1])<.12 and ph.revision==1
    assert p['actual_recurrent_steps']==1 and p['diagnostic_shadow_steps']==1
    y,g=recurrent_collect_latent([a],x,x,depth_heads={'a':ph},group_heads={'a':gh},
        max_private_steps=2,max_rounds=2,max_total_recurrent_steps=4,diagnostic=True,
        oracle=lambda v:threshold(v,.22),learn=True)
    assert float(y[0,1])<.22 and gh.revision==1
    assert g['group_depth']['shadow_recurrent_steps']==2
    assert g['rounds'][0]['receipt']['recurrent_steps']==2
    evidence=pin([p,g]);path=tmp_path/'depth.zip'
    digest=save(path,[a],{'a':ph},{'a':gh},session='s',scope='ga',evidence_sha256=evidence)
    private,depth,_=load(path,[a],expected_sha256=digest,session='s',scope='ga',evidence_sha256=evidence)
    ga=Group('ga','aligned-v1',(a,),private,depth,x,x.clone())
    gb=group('gb',b)
    heads={'ga':{'a':ReflectionHead('ga',a)},'gb':{'b':ReflectionHead('gb',b)}}
    kw=dict(session='s',episode='e',offers=[('ga','gb')],requests=[('ga','gb')],waves=2,
        max_private_steps=2,max_group_rounds=2,max_total_steps=16,reflection_heads=heads)
    calls=[];hooks=[e.state.register_forward_hook(lambda *_:calls.append(1)) for e in (a,b)]
    try:
        def oracle(states):
            return threshold(states['gb'],0.)
        stopped,r=run([ga,gb],**kw,reflection_diagnostic=True,reflection_oracle=oracle,learn_reflection=True)
        assert r['actual_recurrent_steps']==len(calls)
        assert len(r['waves'])==1 and torch.equal(stopped['gb'],gb.target)
        assert heads['ga']['a'].revision==1 and heads['gb']['b'].revision==0
        calls.clear()
        actual,q=run([ga,gb],**kw)
        assert q['actual_recurrent_steps']==len(calls)
        assert len(q['waves'])==2 and float(actual['gb'][0,1])>0.
        assert q['global_reflection']['shadow_wave'] is None
        assert q['waves'][0]['groups']['ga']['rounds'][0]['receipt']['recurrent_steps']==2
        assert len(q['waves'][0]['groups']['ga']['rounds'])==2
        assert q['waves'][1]['groups']['gb']['rounds'][0]['receipt']['active']==['b']
        assert private['a'].sha256==ph.sha256 and depth['a'].sha256==gh.sha256
        assert not q['semantic_verification'] and not q['release_authorized']
        assert q['token_generation_calls']==0
    finally:
        for h in hooks:h.remove()
