import pytest
from vibeweights.serial_selection_evidence import recommendations,PROTECT,RETAIN,ELIGIBLE


def rows(*,loss_a=False,unused_b=False,baseline_failure=False,save=True):
    out=[]
    for i in range(8):
        def arm(ok=True,members=("a","b","g","z"),work=12):
            return {"correct":ok,"verified":ok,"released":[1.] if ok else None,"utility":float(ok),
                    "members":list(members),"native_forwards":work,"owner_steps":work}
        base=arm(not baseline_failure,("a","g","z") if unused_b else ("a","b","g","z"))
        result={"baseline":base,"exclude-a":arm(not loss_a,("b","g","z"),4 if save else 12),
                "exclude-b":arm(True,("a","g","z"),4 if save else 12),
                "exclude-g":arm(False,("a","b","z"),0),"exclude-z":arm(i<4,("a","b","g"),4),
                "exclude-a-b":arm(False,("g","z"),2),"exclude-a-z":arm(False,("b","g"),2),
                "exclude-b-z":arm(False,("a","g"),2)}
        out.append({"case":i,"family":"rare" if i>=4 else "common","arms":result})
    return out


def evaluate(data,exposure=None):
    return recommendations(["a","b","g","z"],["a","b","z"],data,
        exposure or dict.fromkeys("abgz",8),dict.fromkeys("abgz",20))


def test_redundancy_is_exclusive_and_rare_loss_protects():
    a,c=evaluate(rows())
    assert a["a"]["recommendation"]==a["b"]["recommendation"]==ELIGIBLE
    assert a["g"]["recommendation"]==a["z"]["recommendation"]==PROTECT
    assert a["z"]["families"]["rare"]["losses"]==4
    assert c==[{"owners":["a","b"],"lost_cases":list(range(8)),"constraint":"NOT_BOTH"}]


@pytest.mark.parametrize("data,exposure",[
    (rows(loss_a=True),None),(rows(baseline_failure=True),None),
    (rows(save=False),None),(rows(),{"a":7,"b":8,"g":8,"z":8}),
    (rows()[:3],None)])
def test_no_eligibility_without_all_gates(data,exposure):
    a,_=evaluate(data,exposure)
    assert a["a"]["recommendation"]!=ELIGIBLE


def test_unused_new_owner_is_not_archive_evidence():
    a,c=evaluate(rows(loss_a=True,unused_b=True))
    assert a["a"]["recommendation"]==PROTECT and a["b"]["recommendation"]==RETAIN and c==[]
