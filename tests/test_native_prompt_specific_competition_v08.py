import sys
from pathlib import Path
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_native_prompt_specific_competition as m
from vibeweights.application import Application
from vibeweights.abi import ContractError

def test_fresh_matched_prompt_specific_curriculum(tmp_path):
    a,b=(m.cohort(w) for w in 'ab')
    assert [r['question'] for r in a]==[r['question'] for r in b]
    assert all(x['criterion']!=y['criterion'] for x,y in zip(a[:4],b[:4],strict=True))
    for world in 'ab':
        p=tmp_path/(world+'.sqlite');g,bundle,c=m.material(p,world,'a'*64)
        m.revalidate(p,g,bundle,c,world)
        rows=c['payload']['rows'];assert len(rows)==5
        assert len({r['target'] for r in rows})==3
        assert not {r['prompt'] for r in rows}&{r['question'] for r in m.cohort(world)}
        assert not set(m.NEGATIVE)&{r['question'] for r in m.cohort(world)}
        assert not set(m.NEGATIVE)&{r['prompt'] for r in rows}
        assert all(m.VALUES[world] not in m.held_question(r) for r in m.cohort(world))
        with Application(m.ROOT,journal_path=p,dialogue_owner=g.owner) as app:
            app.semantic_fact('Withdraw.',world=m.WORLD,action='withdraw',query={'subject':m.SUBJECT,'relation':m.RELATION},expected=g.revisions[0])
        with pytest.raises(ContractError):m.revalidate(p,g,bundle,c,world)
