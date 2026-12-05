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


def test_retained_constructor_evidence_counts_owner_instances_not_shared_paths(tmp_path):
    import sys
    from pathlib import Path
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
    try:
        from probe_graph_serial_archive_restore import retained_constructor_match
    finally:
        sys.path.pop(0)
    rows=[{"id":"b","kind":"receiver","root":"wsp","bridge_root":"paired"},
          {"id":"z","kind":"receiver","root":"wsp","bridge_root":"swapped"}]
    w1,w2,b1,b2=object(),object(),object(),object()
    ws=[(tmp_path/"wsp",w1),(tmp_path/"wsp",w2)]
    bs=[(tmp_path/"paired",b1),(tmp_path/"swapped",b2)]
    owners=[("b",w1,b1),("z",w2,b2)]
    assert retained_constructor_match(tmp_path,rows,"a",ws,bs,owners)
    assert not retained_constructor_match(tmp_path,rows,"a",ws,bs,[("a",w1,b1),owners[1]])
    assert not retained_constructor_match(tmp_path,rows,"a",ws+[(tmp_path/"wsp",object())],bs,owners)
    assert not retained_constructor_match(tmp_path,rows,"a",ws,bs,[("b",w2,b1),owners[1]])
