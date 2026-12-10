from pathlib import Path
import sys
import torch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_theta3b_fresh_retention as p


def test_fresh_matched_balanced_cohorts():
    assert not {c['seed'] for c in p.COHORT.values()}&set(p.trained.SEEDS.values())
    x,y=p.data('validation');a,b=p.data('held')
    assert x.shape==a.shape==(300,3,16,16)
    assert torch.bincount(y).tolist()==torch.bincount(b).tolist()==[30]*10
    assert torch.equal(x,p.data('validation')[0]) and not torch.equal(x,a)


def test_two_independent_gates():
    def row(o,a,b):return {'arms':{k:{'accuracy':v} for k,v in {'original':o,'200M':a,'3B':b}.items()}}
    r={'validation':row(.99,.88,.97),'held':row(.97,.87,.94)}
    assert p.gates(r)==dict(original_gate=True,bounded_retention_3b=True,bounded_retention_200m=False,size_advantage_5pp=True)
    r['held']=row(.97,.86,.90)
    assert not p.gates(r)['bounded_retention_3b']
