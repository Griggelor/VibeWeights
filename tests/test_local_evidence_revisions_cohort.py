import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from cohort_local_evidence_revisions import *

def test_fresh_matched_views_and_no_private_leak():
    a,b=map(cohort,WORLDS)
    assert [q["question"] for q in a]==[q["question"] for q in b]
    for q,r in zip(a,b,strict=True):
        assert q["expected"]!=r["expected"]
        for x in (q,r):
            for o in OWNERS:
                assert state(x,o)["requires_abstention"]==x["expected_abstention"][o]
                assert state(x,o)["answer_selected"] is False
                p=prompt(x,o,ARMS[1])
                for other in x["views"][next(k for k in OWNERS if k!=o)]:
                    if other not in x["views"][o]:assert other["evidence_id"] not in p
    q=a[-1]
    assert "No records." in prompt(q,OWNERS[1],ARMS[1])
    assert readout(q,{OWNERS[0]:dict(text=q["expected"],terminated=True),OWNERS[1]:dict(text="Unknown",terminated=True)})["epistemic_pass"]
