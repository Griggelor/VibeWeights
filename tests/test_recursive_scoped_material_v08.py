import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.latent_recursive_birth import birth
from vibeweights.latent_depth_material import scoped_snapshot,save_scoped,load_scoped
from test_latent_group_recurrence_v08 import make

def test_all_recursive_head_kinds_roundtrip_without_alias_or_history(tmp_path):
    e=make('a')
    slots={'private':(e,'private',None,None),'group':(e,'group',None,None),
        'reflection-ga':(e,'reflection','ga',None),'reflection-gb':(e,'reflection','gb',None),
        'offer':(e,'consent','ga','offer'),'request':(e,'consent','gb','request')}
    bindings={}
    for i,(k,(core,kind,scope,role)) in enumerate(sorted(slots.items())):
        h,_=birth(core,kind=kind,scope=scope,role=role,operator='neutral')
        # Constructed distinct material fixture: no learning history asserted.
        h.weights[-1]=i*.125;h.revision=i;h.sha256=h.identity();bindings[k]=(core,h)
    old=scoped_snapshot(bindings);p=tmp_path/'all.zip'
    digest=save_scoped(p,bindings,session='s',evidence_sha256='a'*64)
    heads,m=load_scoped(p,slots,expected_sha256=digest,session='s',evidence_sha256='a'*64)
    assert scoped_snapshot({k:(e,h) for k,h in heads.items()})==old
    for k,h in heads.items():assert h.weights.data_ptr()!=bindings[k][1].weights.data_ptr()
    heads['reflection-ga'].weights.add_(1.)
    assert scoped_snapshot(bindings)==old
    assert m['history_included'] is False and m['admission'] is False
    with pytest.raises(ContractError,match='local scope'):
        load_scoped(p,{**slots,'reflection-ga':(e,'reflection','wrong',None)},
            expected_sha256=digest,session='s',evidence_sha256='a'*64)
    with pytest.raises(ContractError,match='scope and slots'):
        load_scoped(p,slots,expected_sha256=digest,session='other',evidence_sha256='a'*64)
    with pytest.raises(ContractError,match='independently owned'):
        scoped_snapshot({**bindings,'duplicate':bindings['private']})
