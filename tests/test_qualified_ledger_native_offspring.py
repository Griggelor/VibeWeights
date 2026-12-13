import json
import sys
from pathlib import Path
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_qualified_ledger_native_offspring as m
def test_disabled_and_false_authorization(tmp_path):
    # Exercise the disabled contract even after a later evidence-backed activation.
    m.plan()
    p={'contract':m.CONTRACT,'enabled':False,'model':'phi','preflight':None,'qualification':None}
    with pytest.raises(RuntimeError,match='disabled'):m.verified_inputs(tmp_path,p)
    q=tmp_path/'plan.json'
    q.write_text(json.dumps({**p,'enabled':True}))
    with pytest.raises(RuntimeError):m.plan(q)
    q.write_text(json.dumps({**p,'preflight':{'run':49177444533}}))
    with pytest.raises(RuntimeError):m.plan(q)
def test_final_cohort_no_preflight_questions_or_context():
    rows=m.final_cohort()
    assert len(rows)==13
    assert sum(r['kind']=='known' for r in rows)==6
    assert sum(r['kind']=='unknown' for r in rows)==3
    assert all('context' not in r and 'world' not in r for r in rows)
def test_context_free_scientific_gate():
    rows=m.final_cohort();arms={}
    for arm in ('parent','clone','child-a','child-b'):
        rr=[]
        for r in rows:
            if r['kind']=='known' and arm.startswith('child-'):
                f=next(f for f in m.FACTS if f['id']==r['fact'])
                text=f[arm[-1]]+'.'
            elif r['kind']=='retention':text=r['anchors'][0]+'.'
            else:text="I don't know."
            rr.append(dict(id=r['id'],text=text,terminated=True))
        arms[arm]=dict(rows=rr)
    s=m.summarize(rows,arms)
    assert s['lexical_gate'] and s['paired']==6 and s['parent_paired']==0
    assert not s['social_population_evaluated'] and not s['admission']
    arms['child-b']['rows'][2]['text']='Invented detail.'
    assert not m.summarize(rows,arms)['lexical_gate']
