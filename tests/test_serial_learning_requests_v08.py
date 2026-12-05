import pytest
from vibeweights.abi import ContractError
from vibeweights.serial_learning_requests import _demonstrations,plan_learning_requests
from vibeweights.reachability_protocol import encode


def row(payload,i=0):
    return {"payload":payload,"episode":str(i),"verified":False,"released":None},str(i)


def test_opaque_context_never_requests_teacher():
    def forbidden(*args):raise AssertionError("opaque input sent to teacher")
    result=_demonstrations([row([98,i],i) for i in range(16)],forbidden,forbidden)
    assert result["compatible_structures"]==0 and not result["teaching_available"]


def test_disagreement_and_duplicate_structure():
    p=[23,*encode(4,[(0,1),(1,2)],0,3)]
    with pytest.raises(ContractError,match="independent teacher disagreement"):
        _demonstrations([row(p)],lambda _:1,lambda p,y:False)
    result=_demonstrations([row(p,i) for i in range(12)],lambda _:1,lambda p,y:True)
    assert result["compatible_structures"]==1 and result["verified_demonstrations"]==1
    assert not result["teaching_available"]


def test_no_teacher_is_not_a_learnable_opportunity():
    p=[23,*encode(4,[(0,1)],0,3)]
    result=_demonstrations([row(p)],lambda _:None,lambda p,y:True)
    assert result["compatible_structures"]==1 and result["verified_demonstrations"]==0
    assert not result["teaching_available"]


def test_shared_teaching_and_checker_refused():
    f=lambda *args:None
    with pytest.raises(ContractError,match="separate teaching/checking"):
        plan_learning_requests(None,{},opportunity_sha256="a"*64,teacher=f,checker=f,
            teacher_id="teacher",checker_id="checker",teacher_sha256="b"*64,checker_sha256="c"*64,seed=1)
