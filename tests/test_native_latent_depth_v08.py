import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from cohort_native_latent_depth import cohort,ARMS,MAX_DEPTH
def test_fresh_matched_native_depth_cohort():
    r=cohort()
    assert len(r['practice'])==len(r['held'])==16
    assert {q['prompt'] for q in r['practice']}.isdisjoint(q['prompt'] for q in r['held'])
    assert all(sum(x['rule']==k for x in r[s])==6 for s in r for k in ('TAVIK','NELUM'))
    assert ARMS==('fixed1','fixed2','fixed3','adaptive') and MAX_DEPTH==3
