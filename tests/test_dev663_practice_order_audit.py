import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from audit_dev663_practice_order import outcome
from cohort_publication_practice_counterbalance import full_cohort,OWNERS

def test_correct_receiver_blocked_by_public_contradiction():
    q=full_cohort("dotted")["held"][2]
    s=q["observer"];r=next(k for k in OWNERS if k!=s)
    correct=dict(text=q["expected"],terminated=True)
    wrong=dict(text=q["contrary_pattern"],terminated=True)
    rec=dict(contributions={s:wrong,r:correct},verified=False,utility=-1.,
        native_text=dict(communication=dict(published=sorted(OWNERS)),exchange=dict(variants={
            s:{"with":correct,"without":wrong},r:{"with":correct,"without":correct}})))
    v=outcome(q,rec)
    assert v["receiver_correct_group_failed"] and v["source_contradiction_blocks_correct_receiver"]
    assert v["already_generated_uniform_variant_controls"]["with"]["group"]
    assert not v["already_generated_uniform_variant_controls"]["without"]["group"]


def test_withheld_value_never_classified():
    q=full_cohort("dotted")["held"][2]
    s=q["observer"];r=next(k for k in OWNERS if k!=s)
    correct=dict(text=q["expected"],terminated=True)
    rec=dict(contributions={s:None,r:correct},verified=True,utility=1.,
        native_text=dict(communication=dict(published=[r]),exchange=dict(variants={})))
    v=outcome(q,rec)
    assert v["group_correct"] and v["receiver_correct"] and not v["source_public"]
    assert set(v["public_final_states"])=={r}
