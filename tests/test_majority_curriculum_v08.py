from copy import deepcopy
import pytest
from vibeweights.abi import ContractError
from vibeweights.majority_curriculum import PLAN,HELD,draw_rows,audit_rows,breakdown


def test_curriculum_preregistered_equal_budget_and_ood():
    counts = {s:sum(2*n for split,_,n in PLAN if split==s) for s in {x[0] for x in PLAN}}
    assert counts["shared"]==16 and counts["narrow"]==counts["diverse"]==32
    assert sum(counts.values())==224 and all(counts[s]==48 for s in HELD)
    sizes={size for s,size,_ in PLAN if s in ("shared","diverse")}
    assert sizes=={8,10,11} and sizes.isdisjoint(size for s,size,_ in PLAN if s=="size_ood")


def test_curriculum_pair_audit_and_disjointness():
    plan=(("shared",8,1),)
    rows=draw_rows((),plan)
    assert rows==draw_rows((),plan)
    assert len(rows)==2 and {r["expected"] for r in rows}=={0,1}
    audit_rows(rows,(),plan)
    with pytest.raises(ContractError,match="structure exclusion"):
        audit_rows(rows,{rows[0]["structure"]},plan)
    bad=deepcopy(rows)
    bad[0]["expected"]=1-bad[0]["expected"]
    with pytest.raises(ContractError,match="independent labels"):
        audit_rows(bad,(),plan)
    with pytest.raises(ContractError,match="pair cardinality"):
        audit_rows(rows[:1],(),plan)
    y=[r["expected"] for r in rows]
    report=breakdown(rows,[1,1],y)
    assert report["size"]["8"]=={"cases":2,"correct":1,"relabel_correct":2,"false_positive":1,"false_negative":0}
