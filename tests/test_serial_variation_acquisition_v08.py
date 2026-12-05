import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.serial_variation_acquisition import _teacher,AcquiredVariation
from vibeweights.qwen3_fragments import _hash


def test_teacher_requires_exact_pinned_balanced_cohort_before_encoding():
    with pytest.raises(ContractError,match="pinned teacher cohort"):
        _teacher([],_hash([]),set())
    rows=[{"payload":[2,0,1,0],"expected":0}]*48
    with pytest.raises(ContractError,match="pinned teacher cohort"):
        _teacher(rows,"0"*64,set())
    with pytest.raises(ContractError,match="structural overlap"):
        _teacher(rows,_hash(rows),set())


def test_unsupported_experimental_transport_abstains_without_material_access():
    child=AcquiredVariation.__new__(AcquiredVariation)
    assert child.predict([98,1]) is None
