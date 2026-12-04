import pytest
from vibeweights.abi import ContractError
from vibeweights.graph_native_qualification import extend_qualified_population


def test_qualified_growth_rejects_untyped_candidate():
    with pytest.raises(ContractError):extend_qualified_population(None,"s",None,expected_sha256="0"*64,weight_budget_bytes=0)
