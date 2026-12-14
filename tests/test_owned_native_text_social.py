import sys
from pathlib import Path
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_owned_native_text_social as m
from vibeweights.owned_native_text_peer import OwnedNativeTextPeer
from vibeweights.abi import ContractError

def test_reference_no_answer_leakage_and_duplicate_neutrality():
    rows=m.cohort()
    assert len(rows)==len({r['question'] for r in rows})==6
    for r in rows:
        a=r['answer'];o=m.oracle(r)
        assert a.casefold() not in r['question'].casefold()
        assert o(())==(False,0.)
        assert o((a,))==o((a,a))==(True,1.)
        assert o((a,'Wrong city.'))==(False,-1.)
        assert not o((a+' or elsewhere',))[0]

def test_owned_native_peer_requires_real_material(tmp_path):
    with pytest.raises(ContractError):
        OwnedNativeTextPeer('missing',tmp_path/'missing','a'*64)
