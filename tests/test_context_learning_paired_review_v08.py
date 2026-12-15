import sys
from pathlib import Path
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from vibeweights.abi import ContractError
from vibeweights.dialogue_learning import pin
from cohort_native_context_learning import cohort,assess,totals
from review_context_learning import compare

def reports():
    out={}
    for p in ('ribbed','dotted'):
        tasks=cohort(p);arms={}
        for arm in ('parent','recall-only','context-contrast'):
            rows=[]
            for q in tasks:
                text=q['expected']
                if arm=='parent' and q['kind']=='recall':text='Unknown'
                if arm=='recall-only' and q['kind']!='retention':text=p+' capsules only.'
                a=dict(text=text,terminated=True,prefix_sha256=pin(q['prompt']))
                rows.append(dict(id=q['id'],answer=a,assessment=assess(q,a)))
            arms[arm]=dict(rows=rows,totals=totals(rows))
        out[p]=dict(cohort=tasks,cohort_sha256=pin(tasks),arms=arms)
    return out

def test_paired_review_distinguishes_recall_and_context_and_missing_arms():
    r=reports();v=compare(r)
    assert v['complete_comparison'] and v['bounded_evidence_profile']['all_bounded_criteria']
    assert v['arms']['recall-only']['paired_context_free_recall']==2
    assert v['arms']['recall-only']['conditional_pairs']==0
    assert v['arms']['context-contrast']['conditional_pairs']==4 and not v['admission']
    del r['dotted']['arms']['context-contrast']
    v=compare(r);assert not v['complete_comparison'] and v['bounded_evidence_profile'] is None
    r=reports();r['ribbed']['arms']['recall-only']['rows'][0]['assessment']['verified']=False
    with pytest.raises(ContractError,match='independent bounded response assessment'):compare(r)
