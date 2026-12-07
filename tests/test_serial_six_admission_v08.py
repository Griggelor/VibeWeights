import json
from pathlib import Path
import pytest
from vibeweights.abi import ContractError
from vibeweights.qwen3_fragments import _hash
from vibeweights.serial_six_admission import _report,_rows,_bases

def test_actual_positive_evidence_and_negative_controls():
    proof=json.loads((Path(__file__).resolve().parents[1]/"evidence/v08-dev216-assimilation-actual.json").read_text())
    _report(proof,_hash(proof))
    with pytest.raises(ContractError,match="actual positive"):
        _report(proof,"0"*64)
    bad={**proof,"assimilation_pass":False}
    with pytest.raises(ContractError,match="actual positive"):
        _report(bad,_hash(bad))
    bad={**proof,"held":{**proof["held"],"24":{**proof["held"]["24"],"correct":47}}}
    with pytest.raises(ContractError,match="recomputed held"):
        _report(bad,_hash(bad))
