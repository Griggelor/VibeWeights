import numpy as np
import pytest
from vibeweights.esa_prompt_intervention import paired_rows,EDITS,feature_metrics
from vibeweights.esa_public_cohort import manifest

def test_exact_original_suffix_only_intervention():
    by={r["id"]:r for r in manifest("capsule")["payload"]["held"]}
    rows=paired_rows()
    assert len(rows)==6
    for p in rows:
        k=p["id"];o,a=p["original"],p["ablation"];s,r=EDITS[k]
        assert o==by[k]
        assert a["prompt"]==o["prompt"][:-len(s)]+r
        assert {k:v for k,v in a.items() if k!="prompt"}=={k:v for k,v in o.items() if k!="prompt"}
        assert "Unknown" not in a["prompt"]
    assert sum(p["original"]["kind"]=="acquisition" for p in rows)==4

def test_geometry_known_orthogonal_oracle():
    a=np.eye(4);b=np.eye(5,4);x=np.array([1.,0.,0.,0.,0.]);y=np.array([0.,0.,0.,0.,1.])
    m=feature_metrics(x,y,a,b)
    assert m["original"]["basis_energy_fraction"]==1
    assert m["ablation"]["basis_energy_fraction"]==0
    assert m["input_cosine"]==0 and m["intended_residual_difference_norm"]==1
    assert feature_metrics(x,x,a,b)["actual_native_input_identity"]
    with pytest.raises(ValueError):feature_metrics(x,y,a,np.zeros_like(b))
