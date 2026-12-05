import pytest
from vibeweights.abi import ContractError
from vibeweights.serial_perception_migration import allocate,encode,slot


def test_real_collision_preserves_learnt_slot_and_separates_new_symbol():
    assert slot(22)==slot(23)==10
    assert slot(21)==slot(99)==28
    observed={21,22,23,77,98,99};trained={21,22,98}
    a=allocate(observed,trained)
    assert a==allocate(reversed(sorted(observed)),reversed(sorted(trained)))
    assert len(set(a.values()))==len(observed)
    assert all(a[str(k)]==slot(k) for k in trained)
    assert encode(a,[98,1])!=encode(a,[99,1])
    with pytest.raises(ContractError,match="unknown symbol"):encode(a,[76,1])


def test_ambiguous_learned_collision_and_capacity_are_refused():
    with pytest.raises(ContractError,match="ambiguous learned collision"):allocate({22,23},{22,23})
    with pytest.raises(ContractError,match="capacity"):allocate(range(33),set())
    with pytest.raises(ContractError,match="registry integrity"):encode({"77":2,"98":2},[98,1])
