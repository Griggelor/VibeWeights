import pytest
from vibeweights.abi import ContractError
from vibeweights.social_serial import _cost
from vibeweights.serial_second_peer import expanded_heads,full_subset_plan,NEW_OWNER

def test_preserve_current_25_and_append_11_neutral_heads():
    owners={"g","a","b","c","learned"}
    old={(o,p):(tuple([.75]*32),3,"prior","origin") for o in owners for p in ["",*sorted(owners-{o})]}
    new=expanded_heads(old,owners)
    assert len(new)==36 and all(new[k] is v for k,v in old.items())
    assert len(set(new)-set(old))==11
    assert all(v==(tuple([0.]*32),0,"","neutral") for k,v in new.items() if k not in old)
    with pytest.raises(ContractError,match="exact current"):
        expanded_heads(dict(list(old.items())[:-1]),owners)

def test_full_six_owner_subset_projection_is_not_old_cap():
    class Local:
        def cost(self,p):return _cost(native=1,buffers=2)
    peers={str(i):Local() for i in range(6)}
    total=full_subset_plan(peers,[24,1])
    assert total["subsets"]==total["oracle_calls"]==64
    assert total["owner_steps"]==total["native_forwards"]==192
    assert total["buffer_bytes"]==384
    with pytest.raises(ContractError,match="exact topology"):
        full_subset_plan(dict(list(peers.items())[:-1]),[24,1])
