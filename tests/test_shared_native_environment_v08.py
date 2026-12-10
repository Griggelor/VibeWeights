import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.native_cached_language import CachedNativeGenerator
from vibeweights.native_language import NativeLanguageExpert
from vibeweights.environment import Environment,Signal,Limits
from test_native_cached_language_v08 import make

def test_same_model_lease_shared_and_separate_model_independent():
    m,a,g=make()
    peer=CachedNativeGenerator(m,source_layer=0,target_layer=1,vocab_size=11,eos_ids=(10,),prefix_limit=12)
    _,_,other=make()
    def observer(_):
        with pytest.raises(ContractError):peer((1,),1)
        assert other((1,),1)
    g.generate((1,2),3,observe=observer)
    assert peer((1,),1)
    assert all(not l._forward_hooks for l in m.model.layers)

def test_environment_proposals_remain_unverified_and_release_is_external():
    m,a,g=make();ids=(1,2,3);expected=g(ids,4)
    e=NativeLanguageExpert('native',g,vocab_size=11,input_limit=8,output_limit=4)
    goal=('global','language:proposal');inputs=(Signal('global','language:tokens',ids),)
    run=Environment([e],{}).run(inputs,goal,limits=Limits(steps=1,rounds=2,signals=4))
    assert run['status']=='STAGNATION' and run['value'] is None
    assert tuple(run['hypotheses'][0]['values'])==expected
    verified=Environment([e],{goal:lambda snapshot,v:v==expected}).run(inputs,goal,
        limits=Limits(steps=1,rounds=2,signals=4))
    assert verified['status']=='OK' and tuple(verified['value'])==expected
    denied=Environment([e],{goal:lambda snapshot,v:False}).run(inputs,goal,
        limits=Limits(steps=1,rounds=2,signals=4))
    assert denied['status']=='STAGNATION' and denied['value'] is None
