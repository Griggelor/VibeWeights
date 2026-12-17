import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from cohort_local_evidence_state import *

def test_fresh_matched_local_state_and_no_answer_in_status():
    a,b=map(cohort,WORLDS)
    assert [q["question"] for q in a]==[q["question"] for q in b]
    for q,r in zip(a,b,strict=True):
        assert q["expected"]!=r["expected"]
        for x in (q,r):
            s,t=[inputs(x,o)[0] for o in OWNERS]
            assert s==t and s["requires_abstention"]==x["expected_abstention"]
            for o in OWNERS:
                p=prompt(x,o,ARMS[0]);v=prompt(x,o,ARMS[1])
                assert v.replace(local_instruction(s)+"\n","")==p
                assert not s["answer_selected"]
        assert local_instruction(inputs(q,OWNERS[0])[0])==local_instruction(inputs(r,OWNERS[0])[0])

def test_epistemic_pass_is_not_stipulated_truth():
    q=cohort("dotted")[2]
    a={o:dict(text="Unknown",terminated=True) for o in OWNERS}
    assert readout(q,a)["epistemic_pass"] and not readout(q,a)["group_law_correct"]
