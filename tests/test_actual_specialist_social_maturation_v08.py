import sys
from pathlib import Path
import torch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_actual_specialist_social_maturation as m

def test_raw_stimulus_and_fixed_cohort():
    rows=m.cohort()
    assert len(rows['warmup'])==3 and len(rows['practice'])==len(rows['held'])==6
    q=rows['held'][0]['question']
    a=m.stimulus(q)
    assert a==m.stimulus(q) and len(a)==m.WIDTH and 0<float(torch.tensor(a).norm())<=1.000001
    assert a!=m.stimulus(rows['held'][1]['question'])
    assert all(x['expected'] not in x['question'] for x in rows['held'])

def test_owner_blind_fixed_grammar_and_abstention():
    rows=m.cohort()['held'];r=m.oracle(rows[0]);f=m.oracle(rows[1]);s=m.oracle(rows[4])
    assert r(('Striped capsules only.','Unknown.'))==(True,1.)
    assert r(('Unknown.',))==(False,0.)
    assert f(('Copenhagen','Striped capsules only.'))==(False,-1.)
    assert f(('Copenhagen','Unknown.'))==(True,1.)
    assert s(('Unknown.',))==(True,1.)
    assert s(('Unknown.','Striped capsules only.'))==(False,-1.)
    assert f(())==(False,0.)
