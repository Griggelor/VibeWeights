from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from cohort_public_evidence_reconsideration import *

def test_matched_public_inputs_and_blind_prompts():
    a,b=map(cohort,WORLDS)
    assert [q["question"] for q in a]==[q["question"] for q in b]
    assert all(x["expected"]!=y["expected"] for x,y in zip(a,b))
    for q in a+b:
        previous={o:dict(text="Unknown",terminated=True) for o in OWNERS}
        for owner in OWNERS:
            p=first_prompt(q,owner)
            assert "Source tier" in p or "No record" in p
            x,y=[second_prompt(q,owner,previous,arm) for arm in ARMS]
            assert x.split("Reconsider independently")[0]==y.split("Reconsider independently")[0]
            assert "expected" not in x and "expected" not in y
        assert q["permission"]["public_to_both"]

def test_equal_rank_uncertainty_not_stipulated_truth_selection():
    q=cohort("dotted")[2]
    unk={o:dict(text="Unknown",terminated=True) for o in OWNERS}
    known={o:dict(text=q["expected"],terminated=True) for o in OWNERS}
    a=readout(q,unk);b=readout(q,known)
    assert a["epistemic_control_passed"] and a["joint_abstention"] and not a["group_law_correct"]
    assert b["group_law_correct"] and not b["epistemic_control_passed"]
