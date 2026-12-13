"""Finite synthetic gradient-free repair of a known corrupted linear expert."""
import argparse,json
from pathlib import Path
import numpy as np
import bounded_weightspace_compiler as c
def execute():
    rng=np.random.default_rng(468)
    # Independent random orthonormal output directions; clean teacher is
    # orthogonal to corruption. This is a deliberately rank-one fixture.
    U,_=np.linalg.qr(rng.normal(size=(8,8)))
    u=U[:,0]
    clean=(U[:,1:]@rng.normal(size=(7,6))).astype(np.float32)
    v=rng.normal(size=6);v/=np.linalg.norm(v)
    bad=(clean.astype(np.float64)+3*np.outer(u,v)).astype(np.float32)
    # Construction uses observed errors for 24 probes; choose groups from
    # the maximum-variance observed coordinate, not the planted corruption.
    X=rng.normal(size=(24,6)).astype(np.float32)
    err=(X@bad.T-X@clean.T).astype(np.float32)
    observed_axis=int(np.argmax(np.var(err.astype(np.float64),axis=0)))
    side=err[:,observed_axis]>0
    c.require(bool(side.any()) and bool((~side).any()),'both contrast groups')
    direction=c.contrast_direction(err[side],err[~side])
    plan=dict(op='attenuate-output',base='bad',direction='contrast',strength=1.)
    budget=3.00001
    d,receipt=c.compile_delta(plan,{'bad':bad,'contrast':direction},budget)
    # Equal material norm wrong-direction control: no target-direction tuning.
    q=direction.astype(np.float64);q/=np.linalg.norm(q)
    axis=np.eye(len(q))[int(np.argmin(np.abs(q)))];other=axis-q*(q@axis);other/=np.linalg.norm(other)
    input_direction=X[0].astype(np.float64);input_direction/=np.linalg.norm(input_direction)
    wrong=(-np.outer(other,input_direction)*c.norm(d)).astype(np.float32)
    # Final independent probe inputs sampled only after all matrices are fixed.
    T=rng.normal(size=(128,6)).astype(np.float32);target=T@clean.T
    variants={'unmodified':bad,'contrast':bad+d,'wrong_direction':bad+wrong}
    mse={k:float(np.mean((T@w.T-target).astype(np.float64)**2)) for k,w in variants.items()}
    c.require(c.digest(bad)==receipt['base_sha256'],'source unchanged')
    return dict(contract='dev468-synthetic-weightspace-repair-v1',scope='synthetic-rank-one-linear-fixture',
                construction_probes=24,independent_probe_inputs=128,receipt=receipt,held_mse=mse,
                wrong_direction_norm=c.norm(wrong),gradient_steps=0,model_reexecution=False,
                synthetic_reference_pass=mse['contrast']<1e-10 and mse['contrast']<mse['unmodified'] and mse['contrast']<mse['wrong_direction'],
                independent_real_expert=False,admission=False)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    r=execute();a.output.write_text(json.dumps(r,sort_keys=True,indent=2,allow_nan=False)+'\n')
    c.require(r['synthetic_reference_pass'],'synthetic reference failure')
