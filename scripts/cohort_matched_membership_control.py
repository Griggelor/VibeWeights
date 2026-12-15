"""Predeclared matched-membership intervention; distinct fictional scopes."""
from vibeweights.dialogue_learning import require
from cohort_joint_conflict_control import cohort as previous,JOINT,WORLDS,OWNERS,ORACLE_ID,oracle,readout,summarize
ARMS=('voluntary','forced-held')
PRACTICE=dict(JOINT)
HELD={k:v for k,v in JOINT.items() if k!='publication_shot'}
SEED=637

def cohort(pattern):
    def fresh(v):
        if isinstance(v,str):return v.replace('-631','-637')
        if isinstance(v,list):return [fresh(x) for x in v]
        if isinstance(v,dict):return {k:fresh(x) for k,x in v.items()}
        return v
    result=fresh(previous(pattern))
    require(all(q['world'].endswith('-637') for rows in result.values() for q in rows),'fresh matched membership scopes')
    return result

def requests(tasks):
    return {q['id']:dict(shots=2 if split=='practice' else 0,seed=SEED)
        for split,rows in tasks.items() for q in rows}

def membership_readout(q,r):
    v=readout(q,r,'joint')
    events=r['events'];members=r['members']
    v.update(members=members,self_activated=r['self_activated'],shot_ids=r['shot_ids'],
        source_member=q['observer'] in members,
        receiver_member=next(k for k in OWNERS if k!=q['observer']) in members,
        invitations=sum(e['kind']=='INVITE' for e in events),
        accepted_invitations=sum(e['kind']=='JOIN' and e['peer'] is not None for e in events))
    return v

def totals(rows):
    v=summarize(rows)
    reads=[x['readout'] for x in rows]
    v.update(empty_memberships=sum(not x['members'] for x in reads),
        source_members=sum(x['source_member'] for x in reads),
        receiver_members=sum(x['receiver_member'] for x in reads),
        self_activations=sum(len(x['self_activated']) for x in reads),
        membership_shots=sum(len(x['shot_ids']) for x in reads),
        invitations=sum(x['invitations'] for x in reads),
        accepted_invitations=sum(x['accepted_invitations'] for x in reads))
    return v
