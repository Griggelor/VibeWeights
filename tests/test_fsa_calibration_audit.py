import numpy as np
import pytest
from vibeweights.fsa_calibration_audit import coverage
def test_observed_envelope_not_unseen_guarantee():
    c=[[[1,0],[0,0]],[[0,0],[0,1]]]
    v=[[[1,0],[0,1]],[[2,0],[0,2]]]
    r=coverage(c,v)
    assert r["mean"]["validation_dominated"]==0
    assert r["sum"]["validation_dominated"]==1
    assert r["isotropic"]["validation_dominated"]==1
    with pytest.raises(ValueError):coverage(c,[[[1,2],[2,1]]])
