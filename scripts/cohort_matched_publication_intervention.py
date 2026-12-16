"""Fresh, explicitly consented fictional publication intervention."""
from vibeweights.dialogue_learning import require,pin
from cohort_joint_conflict_control import cohort as previous,JOINT,WORLDS,OWNERS,ORACLE_ID,oracle,readout,summarize
ARMS=('local','consented-public')
PRACTICE=dict(JOINT)
HELD={k:v for k,v in JOINT.items() if k!='publication_shot'}
BUDGETS={'practice':PRACTICE,'local':HELD,'consented-public':{**HELD,'consented_publication_control':1}}

def cohort(pattern):
    def fresh(v):
        if isinstance(v,str):return v.replace('-631','-646')
        if isinstance(v,list):return [fresh(x) for x in v]
        if isinstance(v,dict):return {k:fresh(x) for k,x in v.items()}
        return v
    result=fresh(previous(pattern))
    require(all(q['world'].endswith('-646') for rows in result.values() for q in rows),'fresh synthetic control scopes')
    return result

def consent_scope(pattern):
    return tuple(q['question'] for q in cohort(pattern)['held'])

def compare(local,control):
    a=local['receipt'];b=control['receipt'];aa=a['native_text'];bb=b['native_text']
    def initial(nt):
        ex=nt['exchange'];return {o:pin(v) for o,v in {**ex['initial'],**ex['private_initial']}.items()}
    require(initial(aa)==initial(bb),'exact independently regenerated initial proposal identities')
    ca=aa['communication'];cb=bb['communication']
    require(a['members']==b['members']==sorted(OWNERS) and cb['published']==sorted(OWNERS)
        and all(ca['decisions'][o]['score']==cb['decisions'][o]['score'] and
            ca['decisions'][o]['head_sha256']==cb['decisions'][o]['head_sha256'] for o in OWNERS),
        'same frozen publication scores and membership')
    if ca['published']==cb['published']:
        require(a['contributions']==b['contributions'] and aa['reception']==bb['reception']
            and a['verified']==b['verified'] and a['utility']==b['utility'],'exact unchanged-exposure control response')
    return dict(episode=a['episode'],kind=local['readout']['kind'],
        group_local=a['verified'],group_control=b['verified'],
        receiver_local=local['readout']['receiver_verified'],receiver_control=control['readout']['receiver_verified'],
        local_public=ca['published'],control_public=cb['published'],
        native_calls_local=a['core_calls'],native_calls_control=b['core_calls'],
        same_initial_proposal_pins=True,original_withheld_text_regraded=False)
