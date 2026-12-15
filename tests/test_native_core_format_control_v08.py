import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from cohort_core_format_control import cohort,assess,summarize,FORMATS

def test_full_answer_format_control_preserves_semantics_and_rejects_ambiguity():
    rows=cohort()
    assert len(rows)==16
    for q in rows:
        a=next(x for x in rows if x['pair']==q['pair'] and x['rule']==q['rule'] and x['swap']!=q['swap'])
        assert a['label']!=q['label'] and a['name']==q['name']
        assert assess(q,'letter',dict(text=q['label'],terminated=True))['strict']
        assert assess(q,'entity',dict(text=q['name'],terminated=True))['strict']
        assert assess(q,'entity',dict(text=q['label']+': '+q['name'],terminated=True))['bounded_content']
        assert not assess(q,'letter',dict(text='A or B',terminated=True))['bounded_content']
        assert not assess(q,'entity',dict(text=q['name'],terminated=False))['bounded_content']
    result=[dict(pair=q['pair'],formats={f:dict(answer=dict(terminated=True),assessment=assess(q,f,dict(text=q['label'] if f=='letter' else q['name'],terminated=True))) for f in FORMATS}) for q in rows]
    assert all(v['strict']==16 and v['all_four_content_correct']==4 for v in summarize(result).values())
