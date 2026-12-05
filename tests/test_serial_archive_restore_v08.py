import pytest
from vibeweights.abi import ContractError
from vibeweights.social_serial_context import ArchivedContextWspPeer
from vibeweights.managed_serial_application import _resident,_size,_release
from vibeweights.serial_archive import require_archive_prepared
from vibeweights.social_serial import FOUR_POLICY


def test_archived_identity_cannot_execute_or_load():
    p=ArchivedContextWspPeer("a","a"*64,197920)
    assert _resident(p)==0 and _size(p)==197920
    assert not hasattr(p,"receiver") and not hasattr(p,"bridge")
    for method in (p.ready,p.cost,p.request,p.publish,p.resolve,p.contribute):
        with pytest.raises(ContractError,match="no executable material"):method([])
    _release([p])
    assert _resident(p)==0


def test_archived_descriptor_cannot_represent_two_removed_owners():
    class P:
        credit_policy=FOUR_POLICY
        cores={"a":ArchivedContextWspPeer("a","a"*64,1),"b":ArchivedContextWspPeer("b","b"*64,1)}
    with pytest.raises(ContractError,match="explicit retained preparation"):
        require_archive_prepared(P(),{"revision":1,"important":[],"archived":["a"]})
