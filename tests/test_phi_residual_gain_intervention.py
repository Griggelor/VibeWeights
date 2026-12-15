from pathlib import Path
import sys
import pytest
import torch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_phi_residual_gain_intervention as p
from vibeweights.causal_instruction import CausalInstructionAdapter


def test_gain_only_output_and_immutable_parent():
    a=CausalInstructionAdapter(8,width=4,max_fraction=.125).eval().requires_grad_(False)
    with torch.no_grad():a.output.weight.normal_(std=.001)
    saved={k:v.clone() for k,v in a.state_dict().items()}
    for gain in p.GAINS:
        b=p.scaled_material(a,gain)
        assert b is not a and b.max_fraction==a.max_fraction
        assert all(not x.requires_grad for x in b.parameters())
        assert all(torch.equal(v,saved[k]) for k,v in a.state_dict().items())
        assert all(torch.equal(v,saved[k]*gain if k=='output.weight' else saved[k]) for k,v in b.state_dict().items())
    with pytest.raises((ValueError,RuntimeError)):p.scaled_material(a,16)


def test_matched_opposite_world_summary():
    row=p.residual.cohort()['practice'][0]
    arms={}
    for name in p.ARMS:
        true=row['labels'].get(name[0],'cedar')
        vals={w:dict(lower={'logp':-5.},capital={'logp':-5.}) for w in p.original.WORDS}
        if name.startswith(('a-x','b-x')):
            vals[true]={'lower':{'logp':-1.},'capital':{'logp':-1.}}
        arms[name]=dict(tokens=[0],targets=vals,delta={'rms':0.},
            physical={'last':{'realized_utilization':0.},'max_realized':0.})
    s=p.summarize({'practice':[dict(id=row['id'],labels=row['labels'],arms=arms)]})['practice']
    for gain in p.GAINS:
        v=s[str(gain)]['lower']
        assert v['learned']['paired_preference']==1
        assert v['control']['paired_preference']==0
        assert v['learned']['mean_margin_change_vs_base']==4.
        assert v['control']['mean_margin_change_vs_base']==0.


def test_fixed_cohort_and_arms():
    assert len(p.ARMS)==len(set(p.ARMS))==14
    assert [len(v) for v in p.residual.cohort().values()]==[8,4,4]
