import sys
from pathlib import Path
import torch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_native_answer_competition as m

def test_fresh_matched_worlds_and_current_material(tmp_path):
    a,b=(m.cohort(w) for w in 'ab')
    assert [r['question'] for r in a]==[r['question'] for r in b]
    assert all(x['criterion']!=y['criterion'] for x,y in zip(a[:4],b[:4],strict=True))
    for world in 'ab':
        p=tmp_path/(world+'.sqlite');g,bundle,c=m.material(p,world,'a'*64)
        m.revalidate(p,g,bundle,c)
        assert all(r['target']==m.VALUES[world].capitalize()+'.' for r in c['payload']['rows'])
        assert not {r['prompt'] for r in c['payload']['rows']}&{r['question'] for r in m.cohort(world)}
        for row in m.cohort(world):
            assert m.VALUES[world] not in str(m.messages(row))
            if row['kind']=='rule':assert m.statement(m.VALUES[world]) in str(m.messages(row,world))
def test_blind_norm_matched_control():
    torch.manual_seed(525);w=torch.randn(32,32)
    a,r=m.blind_weight(w,.02,'a')
    assert r['norm_match'] and a is not None and not torch.equal(a,w)
    assert r['steps']==0 and abs(r['realized_relative_change']-.02)<=.001
