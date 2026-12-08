import pytest
from vibeweights.abi import ContractError
from vibeweights.serial_temporal_peer import groups,expanded_heads,full_subset_plan,NEW_OWNER,LOGICAL_BUFFER_BYTES
from vibeweights.social_serial import _cost

def test_seven_group_enumeration_and_neutral_extension():
    old={str(i) for i in range(6)}
    h={(o,p):(tuple([0.]*32),0,"","old") for o in old for p in ["",*sorted(old-{o})]}
    new=expanded_heads(h,old)
    assert len(new)==49 and all(new[k]==v for k,v in h.items())
    assert len(groups(old|{NEW_OWNER}))==128
    assert sum(map(len,groups(old|{NEW_OWNER})))==448
    assert all(v==(tuple([0.]*32),0,"","neutral") for k,v in new.items() if k not in h)
    with pytest.raises(ContractError):groups(old)

def test_seven_cost_envelope_fixture_only():
    class P:
        def __init__(self,n,b):self.n=n;self.b=b
        def cost(self,p):return _cost(native=self.n,buffers=self.b)
    peers={str(i):P(0,0) for i in range(6)}
    peers[NEW_OWNER]=P(11,LOGICAL_BUFFER_BYTES)
    v=full_subset_plan(peers,[26,0])
    assert v["native_forwards"]==704 and v["buffer_bytes"]==64*LOGICAL_BUFFER_BYTES
    assert v["subsets"]==v["oracle_calls"]==128 and v["owner_steps"]==448
