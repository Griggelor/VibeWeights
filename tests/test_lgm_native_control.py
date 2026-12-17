import numpy as np
from vibeweights.lgm_native_control import design,controls
def test_fixed_design_and_material_match():
    z=np.array([2.,1.,0.]);j=np.array([[1.,0.],[0.,1.],[-1.,0.]])
    a,b,g,pairs,s,gs=design([z]*3,[j,j*2,j*3])
    assert pairs==[[0,1]]*3 and a.shape==(3,2) and min(s,gs)>0
    m=np.array([[1.,.2],[.2,2.]])
    r=controls(a,b,g,m)
    assert np.isclose(r["matched"]["material_norm"],r["fisher"]["material_norm"])
    assert r["parent"]["material_norm"]==0 and set(r)=={"parent","adam_linear","ridge","fisher","matched"}
