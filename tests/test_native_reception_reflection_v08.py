import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from cohort_reception_reflection import cohort,critical_prompt,compare,totals,MODES,OWNERS,CALLS_PER_CASE

def test_individual_reception_can_improve_without_group_gain():
    a,b=OWNERS
    def response(text,token):return dict(text=text,tokens=[token],terminated=True)
    correct=response('correct',1);unknown=response('Unknown',2)
    initial={a:unknown,b:correct}
    variants={m:{a:{'with':correct,'without':unknown},b:{'with':correct,'without':correct}} for m in MODES}
    def assess(row,outputs):
        ok=any(v['text']=='correct' for v in outputs.values())
        return dict(verified=ok,utility=float(ok))
    r=compare(cohort()[0],initial,variants,assess)
    for m in MODES:
        e=r['modes'][m]['evidence'][a]
        assert e['individual_verified_change']==1 and e['group_verified_change']==0
        assert e['individual_repair_without_group_change'] and e['repair_from_initially_verified_peer']
        assert r['modes'][m]['evidence'][b]['individual_verified_change']==0
    assert totals([dict(assessment=r)])['critical']['individual_repairs_without_group_change']==1
    assert len(cohort())*CALLS_PER_CASE==40
    q=cohort()[0];s=critical_prompt(q['question'],('Unknown',True),(('peer claim',True),))
    assert q['expected'] not in s and 'peer claim' in s
