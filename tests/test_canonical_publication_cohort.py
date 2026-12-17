import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from cohort_canonical_publication_runtime import *
from vibeweights.social_native_text import normalize_budget

def test_fresh_matched_arms_and_opposed_worlds():
    a,b=map(full_cohort,WORLDS)
    assert a==cohort(WORLDS[0],ARMS[0])==cohort(WORLDS[0],ARMS[1])
    for split in ("practice","held"):
        assert len(a[split])==len(b[split])==8
        assert all(x["question"]==y["question"] and x["expected"]!=y["expected"] for x,y in zip(a[split],b[split],strict=True))
    assert set(BUDGETS[ARMS[0]])-set(BUDGETS[ARMS[1]])=={"joint_stratified_publication"}
    assert set(BUDGETS[ARMS[1]])-set(BUDGETS[ARMS[0]])=={"joint_canonical_publication"}
    for v in BUDGETS.values():assert normalize_budget(v)==v
