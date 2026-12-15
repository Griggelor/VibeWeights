import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.adaptive_latent import AdaptiveLatentExpert,collect_latent
from vibeweights.latent_sequence_port import SequenceReader,collect_sequence
from vibeweights.latent_local_depth import tensor_sha,LatentDepthHead

def test_local_source_grad_explicit_and_reader_material_independent():
    torch.manual_seed(580)
    e=AdaptiveLatentExpert('a',4,width=3)
    r=SequenceReader('a',4,rank=2)
    s=torch.randn(1,5,4,requires_grad=True);t=torch.randn(1,4,requires_grad=True)
    view,w=r(s,t)
    e.relevance_logits(view,t).sum().backward()
    assert r.key.weight.grad is None and s.grad is None and t.grad is None
    e.zero_grad();r.zero_grad()
    view,w=r(s,t);e.relevance_logits(view,t,source_grad=True).sum().backward()
    assert r.key.weight.grad is not None and float(r.key.weight.grad.norm())>0
    assert s.grad is None and t.grad is None
    assert torch.allclose(w.sum(-1),torch.ones(1))

def test_exact_owner_views_in_existing_environment_and_legacy_parity():
    torch.manual_seed(581);s=torch.randn(1,5,4);t=torch.randn(1,4)
    es=[AdaptiveLatentExpert(k,4,width=3) for k in ('a','b')]
    rs={e.id:SequenceReader(e.id,4,rank=2) for e in es}
    with torch.no_grad():
        for e in es:
            e.gate.weight.zero_();e.gate.bias.fill_(1.)
            e.output.weight.fill_(.1)
        for k,r in rs.items():r.key.weight.zero_();r.query.weight.zero_();r.position[0]=4. if k=='a' else -4.
    d,q=collect_sequence(es,rs,s,t)
    assert q['active']==['a','b'] and q['sequence_reception']['owners']['a']['peak_position']==4
    assert q['sequence_reception']['owners']['b']['peak_position']==0
    assert q['source_views_sha256']['a']!=q['source_views_sha256']['b']
    d2,q2=collect_sequence(list(reversed(es)),rs,s,t)
    assert torch.equal(d,d2) and q==q2
    assert q['sequence_reception']['source_sha256']==tensor_sha(s)
    old,receipt=collect_latent(es,s[:,-1,:],t)
    fixed,fr=collect_latent(es,s[:,-1,:],t,source_views={k:s[:,-1,:] for k in rs})
    assert torch.equal(old,fixed) and receipt=={k:v for k,v in fr.items() if k!='source_views_sha256'}
    h={e.id:LatentDepthHead(e) for e in es}
    _,ar=collect_sequence(es,rs,s,t,depth_heads=h,max_private_steps=2)
    assert ar['recurrent_steps']==2 and ar['token_generation_calls']==0
    with pytest.raises(ContractError,match='reader belongs'):
        collect_sequence(es,{'a':rs['b'],'b':rs['a']},s,t)
    with pytest.raises(ContractError,match='bounded aligned'):
        collect_sequence(es,rs,s.repeat(1,52,1),t)
