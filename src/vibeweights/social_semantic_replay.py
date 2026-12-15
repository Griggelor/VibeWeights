"""Read-only replay of structured independent reception attestations.

The archived oracle annotations are reused, never reverified as world truth.
Reconstruct exact runtime evaluation order from actual response receipts.
"""
from .dialogue_learning import pin,require
from .social_semantic_feedback import Feedback,CONTRACT

def audit_episode(rec):
    nt=rec['native_text'];b=nt['budget'];s=nt['semantic_feedback']
    require(b.get('semantic_feedback')==1 and b.get('local_reception')==1
        and b.get('exchange_rounds')==1 and not any(b.get(k) for k in ('joint_social','adaptive_depth','local_communication')),
        'independent structured reception replay only')
    require(s['contract']==CONTRACT and rec['oracle_id']=='semantic-'+s['verifier_sha256'],
        'exact archived semantic verifier identity')
    annotations={}
    for a in s['annotations']:
        require(type(a) is dict and set(a)=={'text_sha256','feedback_sha256','feedback'}
            and pin(a['feedback'])==a['feedback_sha256'],'exact archived annotation digest')
        key=tuple(a['text_sha256'])
        require(key not in annotations,'unique archived annotation input')
        annotations[key]=a['feedback']
    def archived(texts):
        key=tuple(pin(t) for t in texts)
        require(key in annotations,'actual response requires archived annotation')
        return annotations[key]
    f=Feedback(archived,rec['oracle_id'])
    ex=nt['exchange'];rr=nt['reception'];initial=ex['initial'];variants=ex['variants'];active=rec['contributions']
    owners=sorted(rec['members']);require(len(owners)<=2 and set(initial)==set(active)==set(owners),'exact structured reception coverage')
    # Match the original cached subgroup order: full, empty, removals,
    # singleton assessments. Singleton removal is the initial response,
    # not a subsequently reconsidered private alternative.
    cache={}
    def assessment(group):
        key=tuple(sorted(group))
        if key not in cache:
            outputs=active if list(key)==owners else {o:initial[o] for o in key}
            cache[key]=f.evaluate(outputs)
        return cache[key]
    full=assessment(owners);empty=assessment(())
    without={o:assessment([p for p in owners if p!=o]) for o in owners}
    solo={o:assessment([o]) for o in owners}
    require(full==dict(verified=rec['verified'],utility=rec['utility']) and empty==nt['empty']
        and without==rec['without'] and solo==nt['solo'],'exact annotated public subgroup assessments')
    f.observe_opportunities(initial,ex)
    individual=bool(b.get('individual_reception_credit'))
    if b.get('resolved_semantic_learning'):
        resolution=f.learning_resolution(initial,ex)
        recorded=nt['learning_resolution'];requested=recorded['requested_learning']
        require(type(requested) is bool and recorded=={**resolution,'requested_learning':requested,
            'effective_learning':requested and resolution['all_responses_classified']},'exact archived semantic learning resolution')
        if not recorded['effective_learning']:
            require(not rec['updates'] and not rr['updates'],'unclassified or frozen episode cannot update')
    for o in sorted(rr['decisions']):
        pair={arm:f.evaluate({**active,o:variants[o][arm]}) for arm in ('with','without')}
        require(pair==rr['evidence'][o]['assessments'],'exact annotated conditional group judgments')
        if individual:
            single={arm:f.evaluate({o:variants[o][arm]}) for arm in ('with','without')}
            require(single==rr['evidence'][o]['individual_assessments'],'exact annotated individual judgments')
    require(f.receipt(individual_credit=individual)==s and f.calls==rec['oracle_calls'],
        'exact structured annotation evaluation chronology')
    return dict(annotations=f.calls,evaluations=len(f.evaluations),opportunities=f.opportunities,
        archived_attestations_reused=True,evidence_truth_independently_proven=False)
