import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from cohort_native_latent_group_depth import cohort,ARMS,MAX_ROUNDS

def test_prospective_native_group_cohort():
    rows=cohort()
    assert len(rows['practice'])==len(rows['held'])==16
    assert {q['prompt'] for q in rows['practice']}.isdisjoint(q['prompt'] for q in rows['held'])
    assert all(sum(x['rule']==k for x in rows[s])==6 for s in rows for k in ('TAVIK','NELUM'))
    assert ARMS==('baseline','original','fixed1','fixed2','fixed3','adaptive') and MAX_ROUNDS==3
