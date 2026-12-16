"""Fresh worlds and two independent publication learning histories."""
from vibeweights.dialogue_learning import require
from cohort_joint_conflict_control import cohort as previous,JOINT,WORLDS,OWNERS,ORACLE_ID,oracle,readout as original_readout,summarize
ARMS=('sgd','stratified')
BUDGETS={'sgd':dict(JOINT),'stratified':{**JOINT,'joint_stratified_publication':1}}

def cohort(pattern):
    def fresh(v):
        if isinstance(v,str):return v.replace('-631','-658')
        if isinstance(v,list):return [fresh(x) for x in v]
        if isinstance(v,dict):return {k:fresh(x) for k,x in v.items()}
        return v
    result=fresh(previous(pattern))
    require(all(q['world'].endswith('-658') for rows in result.values() for q in rows),'fresh matched worlds')
    return result

def readout(q,r,arm):
    require(arm in ARMS,'fixed joint fit arm')
    return original_readout(q,r,'joint')
