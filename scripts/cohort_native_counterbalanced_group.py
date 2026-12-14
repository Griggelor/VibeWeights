"""Shared cohort and group aggregation without model imports."""
from cohort_native_counterbalanced_depth import cohort,HELD_NEW
from cohort_native_latent_group_depth import ARMS
from cohort_granite_adaptive import RULES

def totals(rows):
    tasks=cohort()['held'];result={}
    for arm in ARMS:
        records=[x['arms'][arm] for x in rows]
        by_kind={}
        for kind in (*RULES,'neutral'):
            v=[a for a,q in zip(records,tasks,strict=True) if (q['rule'] or 'neutral')==kind]
            by_kind[kind]=dict(cases=len(v),verified=sum(x['readout']['verified'] for x in v),
                recurrent_steps=sum(x['work'] for x in v))
        pairs=sum(all(a['readout']['verified'] for a,q in zip(records,tasks,strict=True) if q['pair']==i)
            for i in range(len(HELD_NEW)))
        result[arm]=dict(by_kind=by_kind,all_four_rule_position_cases_correct=pairs,pair_count=len(HELD_NEW))
    return result
