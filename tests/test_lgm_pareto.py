import numpy as np
from vibeweights.lgm_pareto import study,MUS
def test_fixed_study():
    rows=study()
    assert len(rows)==72
    for seed in range(12):
        r=[x for x in rows if x["seed"]==seed]
        assert tuple(x["mu"] for x in r)==MUS
        assert all(np.isclose(x["material_norm"],x["matched_norm"],rtol=1e-12) for x in r)
        assert all(b["fisher"]<=a["fisher"]+1e-12 for a,b in zip(r,r[1:]))
        assert np.isclose(r[0]["kl"],r[0]["matched_kl"])
