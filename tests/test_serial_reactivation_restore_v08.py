import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.serial_reactivation_restore import restore_reactivated


def test_reactivated_restore_refuses_aliased_evidence_before_load(tmp_path):
    h=Cooperation()
    try:
        with pytest.raises(ContractError,match="distinct hosts"):
            restore_reactivated(h,"s","a"*64,archived_source=h,source=h,selection_audit=h,archive_audit=h,full_audit=h,
                utility_cases=[],selection_cases=[],evidence_oracle_id="selection187",utility_oracle_id="reactivation191",
                material_root=tmp_path,weight_budget_bytes=692980,oracle_id="reactivation192",verifier_sha256="b"*64,
                policy_sha256="c"*64,readback_sha256="d"*64)
    finally:h.close()
