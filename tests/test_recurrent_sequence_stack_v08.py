"""Constructed numeric causal chain, not a native semantic efficacy test."""
import torch
from vibeweights.latent_sequence_port import SequenceReader,reader_pin
from vibeweights.latent_sequence_material import save,load
from vibeweights.latent_local_depth import LatentDepthHead
from vibeweights.latent_group_recurrence import recurrent_collect_latent
from test_latent_group_recurrence_v08 import make

def test_changed_local_view_can_recruit_later_group_member_and_restore(tmp_path):
    a,b=make('a'),make('b')
    ra,rb=SequenceReader('a',2,rank=1),SequenceReader('b',2,rank=1)
    with torch.no_grad():
        b.gate.weight.zero_();b.gate.weight[0,1]=1.;b.gate.bias.fill_(-1.05)
        rb.key.weight.copy_(torch.tensor([[0.,1.]]))
        rb.query.weight.copy_(torch.tensor([[0.,10.]]));rb.position.zero_()
    es=[a,b];hs={e.id:LatentDepthHead(e) for e in es}
    s=torch.tensor([[[0.,1.],[1.,0.]]]);x=s[:,-1,:].clone()
    kw=dict(depth_heads=hs,max_private_steps=1,max_rounds=2,max_total_recurrent_steps=4,
        source_sequence=s,max_reader_token_visits=8)
    readers={'a':ra,'b':rb};calls=[];hooks=[e.state.register_forward_hook(lambda *_:calls.append(1)) for e in es]
    try:
        y,r=recurrent_collect_latent(es,x,x,**kw,sequence_readers=readers)
        assert [q['receipt']['active'] for q in r['rounds']]==[['a'],['a','b']]
        assert r['actual_recurrent_steps']==len(calls)==3
        assert r['sequence_recurrence']['actual_token_visits']==8
        p=tmp_path/'b.zip';sha=save(p,b,rb,space='aligned-v1',evidence_sha256='a'*64)
        cold,_=load(p,b,space='aligned-v1',expected_sha256=sha,evidence_sha256='a'*64)
        z,q=recurrent_collect_latent(es,x,x,**kw,sequence_readers={'a':ra,'b':cold})
        assert torch.equal(y,z) and r==q
        prior=reader_pin(rb)
        with torch.no_grad():cold.query.weight.zero_()
        z,q=recurrent_collect_latent(es,x,x,**kw,sequence_readers={'a':ra,'b':cold})
        assert [u['receipt']['active'] for u in q['rounds']]==[['a'],['a']]
        assert q['actual_recurrent_steps']==2 and float(z[0,1])<float(y[0,1])
        assert reader_pin(rb)==prior and not q['release_authorized']
    finally:
        for h in hooks:h.remove()
