import pytest
from vibeweights.abi import ContractError
from vibeweights.serial_archive import require_archive_prepared,validate_archive_event,CONTRACT
from vibeweights.social_serial import FOUR_POLICY


def test_archive_rejects_multiple_owners_and_nonserial():
    class P:
        credit_policy=FOUR_POLICY
        cores={"a":None,"b":None}
    with pytest.raises(ContractError,match="residency policy"):
        require_archive_prepared(P(),{"revision":1,"important":[],"archived":["a","b"]})
    with pytest.raises(ContractError,match="residency policy"):
        require_archive_prepared(P(),{"revision":2,"important":[],"archived":["a"]})


def test_archive_event_cannot_be_generic_or_second_transition():
    with pytest.raises(ContractError,match="single explicit transition"):
        validate_archive_event(None,"s",{"revision":2},{"contract":CONTRACT},{"a":"ARCHIVED"})
    with pytest.raises(ContractError,match="single explicit transition"):
        validate_archive_event(None,"s",{"revision":1,"prior":"","old":"ACTIVE","target":"ARCHIVED"},
                               {"contract":"social-selection-v1"},{})
