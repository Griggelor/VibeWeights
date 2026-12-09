import pytest
from vibeweights.serial_seven_local_learning import select,step
from vibeweights.serial_temporal_peer import NEW_OWNER
from vibeweights.abi import ContractError

def heads():
    ids=set("abcdef")|{NEW_OWNER}
    h={(o,p):(tuple([0.]*32),0,"","neutral") for o in ids for p in ["",*sorted(ids-{o})]}
    return ids,h

def test_local_activation_only_after_reward_and_frozen_no_shot():
    ids,h=heads();z=[0.]*32;z[17]=1.
    assert select(h,z,ids,seed=1,explore=False)["members"]==[]
    assert len(select(h,z,ids,seed=1,explore=True)["shot_ids"])==1
    base=dict(h)
    for i in range(3):
        h[NEW_OWNER,""],record=step(h[NEW_OWNER,""],z,1.,episode=str(i),owner=NEW_OWNER,previous_sha256="0"*64)
    assert select(h,z,ids,seed=1,explore=False)["self_activated"]==[NEW_OWNER]
    assert all(h[k]==v for k,v in base.items() if k!=(NEW_OWNER,""))
    z[17]=0.;z[3]=1.
    assert select(h,z,ids,seed=1,explore=False)["members"]==[]

def test_local_invite_independent_acceptance():
    ids,h=heads();z=[1.]+[0.]*31
    def weight(v):return (tuple([v]+[0.]*31),0,"","fixture")
    h["a",""]=weight(.8);h["a","b"]=weight(.6);h["a","c"]=weight(.6);h["c",""]=weight(-.2)
    result=select(h,z,ids,seed=1,explore=False)
    assert result["self_activated"]==["a"] and result["members"]==["a","b"]
    assert result["invitations"]==[{"owner":"a","peer":"b","accepted":True},{"owner":"a","peer":"c","accepted":False}]
    with pytest.raises(ContractError):select(h,[0.]*32,ids,seed=1,explore=False)
