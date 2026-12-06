"""Small negative boundary checks; the actual readback runs in its own CI job."""
import pytest
from vibeweights.abi import ContractError
from vibeweights.qwen3_fragments import _hash
from vibeweights.serial_persistent_assimilation import _all_true, _measurement, COMPARE_GATES


def test_gate_values_are_exact_booleans_and_complete():
    valid = dict.fromkeys(COMPARE_GATES, True)
    assert _all_true(valid, COMPARE_GATES)
    assert not _all_true({**valid, "retention": 1}, COMPARE_GATES)
    assert not _all_true({**valid, "retention": False}, COMPARE_GATES)
    assert not _all_true({**valid, "extra": True}, COMPARE_GATES)
    assert not _all_true({k: v for k, v in valid.items() if k != "retention"}, COMPARE_GATES)


def test_refuse_initial_control_or_repin_negative_comparison():
    negative = {"contract": "serial-perception-runtime-matched-v1", "status": "COMPLETED",
                "measurement_pass": True, "perception_runtime_pass": False, "admitted": False}
    for arm in ("clone-initial", "clone-trained"):
        with pytest.raises(ContractError, match="positive matched evidence"):
            _measurement(negative, _hash(negative), {}, {}, [], [], "source", arm)
