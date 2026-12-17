"""Fresh balanced public-causal learning opportunities, legacy/canonical fit only."""
from vibeweights.dialogue_learning import require
from cohort_publication_practice_counterbalance import full_cohort as previous,observation_counts,WORLDS,OWNERS,ORACLE_ID,oracle,summarize
from cohort_joint_publication_fit_control import BUDGETS as BASE,readout as original_readout
ARMS=("legacy-ridge","canonical-ridge")
BUDGETS={"legacy-ridge":dict(BASE["stratified"]),"canonical-ridge":{**BASE["sgd"],"joint_canonical_publication":1}}

def full_cohort(pattern):
    def fresh(v):
        if isinstance(v,str):return v.replace("dev663","dev674")
        if isinstance(v,list):return [fresh(x) for x in v]
        if isinstance(v,dict):return {k:fresh(x) for k,x in v.items()}
        return v
    result=fresh(previous(pattern))
    require(all("dev674" in q["world"] for v in result.values() for q in v),"fresh synthetic scopes")
    return result

def cohort(pattern,arm):
    require(arm in ARMS,"fixed canonical comparison arm")
    return full_cohort(pattern)

def readout(q,r,arm):
    require(arm in ARMS,"fixed canonical comparison arm")
    return original_readout(q,r,"stratified")
