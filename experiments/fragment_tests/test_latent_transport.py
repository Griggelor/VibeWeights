"""Native activation packet parity and fail-closed recipient provenance."""
import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.qwen3_fragments import FragmentStore
from vibeweights.latent_transport import LatentTransport,decode_packet,_encode
from test_qwen3_a0 import snapshot,build


def test_independent_native_fragment_transport(snapshot,tmp_path):
    root=tmp_path/'fragments';build(snapshot,root)
    snapshot.rename(tmp_path/'original-unavailable')
    tokens=[7,12,17,4]
    store=FragmentStore(root);expected=store.replay(2,[tokens])[0]
    sender=LatentTransport(FragmentStore(root))
    packet=sender.start(tokens,2,session='s',episode='e')
    m,h=decode_packet(packet)
    assert m['boundary']==2 and h.shape==(1,4,32)
    assert 'tokens' not in m
    path=tmp_path/'activation.packet';path.write_bytes(packet)
    # Recipient owns a new store handle and receives only serialized bytes.
    receiver=LatentTransport(FragmentStore(root))
    packet=receiver.advance(path.read_bytes(),4,session='s',episode='e')
    packet=LatentTransport(FragmentStore(root)).advance(packet,5,session='s',episode='e')
    actual=LatentTransport(FragmentStore(root)).logits(packet,session='s',episode='e')
    assert torch.equal(actual,expected)
    m,_=decode_packet(packet)
    assert [(x['start'],x['stop']) for x in m['route']]==[(0,2),(2,4),(4,5)]


def test_packet_tamper_wrong_session_and_route_refused(snapshot,tmp_path):
    root=tmp_path/'fragments';build(snapshot,root)
    t=LatentTransport(FragmentStore(root))
    p=t.start([7,9],2,session='s',episode='e')
    with pytest.raises(ContractError,match='recipient identity'):t.advance(p,4,session='other',episode='e')
    with pytest.raises(ContractError,match='recipient identity'):t.advance(p,4,session='s',episode='other')
    with pytest.raises(ContractError,match='terminal boundary'):t.logits(p,session='s',episode='e')
    with pytest.raises(ContractError,match='bridge not approved'):t.translate(p,'0'*64,session='s',episode='e')
    raw=bytearray(p);raw[-1]^=1
    with pytest.raises(ContractError,match='envelope integrity'):decode_packet(bytes(raw))
    m,h=decode_packet(p)
    meta={k:v for k,v in m.items() if k not in ('shape','dtype','payload_sha256')}
    wrong={**meta,'route':[{'kind':'span','start':0,'stop':2,'blocks':['0'*64]*2}]}
    with pytest.raises(ContractError,match='block provenance'):t.advance(_encode(wrong,h),4,session='s',episode='e')
    wrong={**meta,'boundary':3}
    with pytest.raises(ContractError,match='boundary binding'):t.advance(_encode(wrong,h),4,session='s',episode='e')
    wrong={**meta,'store_sha256':'0'*64}
    with pytest.raises(ContractError,match='recipient identity'):t.advance(_encode(wrong,h),4,session='s',episode='e')
    wrong={**meta,'boundary':3,'route':[*meta['route'],{'kind':'bridge','start':2,'stop':3,'manifest_sha256':'0'*64,'artifact_sha256':'1'*64}]}
    with pytest.raises(ContractError,match='bridge not approved'):t.advance(_encode(wrong,h),4,session='s',episode='e')
    with pytest.raises(ContractError,match='byte bound'):decode_packet(b'bad')
