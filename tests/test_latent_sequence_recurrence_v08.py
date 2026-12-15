import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.latent_sequence_port import SequenceReader,reader_pin
from vibeweights.latent_local_depth import LatentDepthHead
from vibeweights.latent_group_depth import GroupDepthHead
from vibeweights.latent_group_recurrence import recurrent_collect_latent
from test_latent_group_recurrence_v08 import make

def test_local_view_recomputed_on_changed_shared_state():
    e=make('a');h=LatentDepthHead(e);reader=SequenceReader('a',2,rank=1)
    with torch.no_grad():
        reader.key.weight.copy_(torch.tensor([[0.,1.]]))
        reader.query.weight.copy_(torch.tensor([[0.,1.]]))
        reader.position.zero_()
    # Last source is x, first token keys prefer y. After first round y grows.
    seq=torch.tensor([[[0.,1.],[1.,0.]]]);x=seq[:,-1,:].clone()
    kw=dict(depth_heads={'a':h},max_private_steps=1,max_rounds=2,max_total_recurrent_steps=2,
        source_sequence=seq,sequence_readers={'a':reader},max_reader_token_visits=4)
    calls=[];hook=e.state.register_forward_hook(lambda *_:calls.append(1));old=reader_pin(reader)
    try:
        with pytest.raises(ContractError,match='token-visit preflight'):
            recurrent_collect_latent([e],x,x,**{**kw,'max_reader_token_visits':3})
        assert calls==[]
        y,r=recurrent_collect_latent([e],x,x,**kw)
        a,b=[row['receipt']['sequence_reception']['owners']['a'] for row in r['rounds']]
        assert a['attention_sha256']!=b['attention_sha256'] and a['view_sha256']!=b['view_sha256']
        assert r['sequence_recurrence']['actual_token_visits']==4 and len(calls)==2
        assert r['sequence_recurrence']['shadow_token_visits']==0
        assert reader_pin(reader)==old and r['token_generation_calls']==0
        assert not r['release_authorized'] and not r['semantic_verification']
        gh=GroupDepthHead(e);calls.clear()
        _,q=recurrent_collect_latent([e],x,x,**kw,group_heads={'a':gh},diagnostic=True,
            oracle=lambda v:(bool(v[0,1]>.15),float(v[0,1]>.15)))
        assert q['sequence_recurrence']['actual_token_visits']==4 and q['sequence_recurrence']['shadow_token_visits']==2
        assert q['sequence_recurrence']['applied_token_visits']==2 and reader_pin(reader)==old
    finally:hook.remove()
