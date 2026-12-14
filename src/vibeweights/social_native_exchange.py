"""One bounded synchronous exchange over already selected local members.

The initial independent generations are identical inputs for every subgroup
and reused as immutable evidence. Every peer-conditioned subgroup response is
a real new call. No verifier call or target answer is visible until all
interventions are finished. No central answer synthesis.
"""
from .dialogue_learning import pin,require
from .social_native_text import validate_reply

def plan(group,exchange):
    group=tuple(sorted(group))
    require(len(group)==len(set(group)) and (not exchange or len(group)<=3),'bounded exchange membership')
    groups=sorted({group,(),*((k,) for k in group),
                    *(tuple(p for p in group if p!=k) for k in group)},key=lambda g:(len(g),g))
    require(exchange in (0,1,2) and (exchange!=2 or len(group)<=2),'bounded exchange protocol')
    calls=len(group)+(3*len(group) if exchange==2 and len(group)==2 else
                      sum(len(g) for g in groups if len(g)>1) if exchange==1 else 0)
    return groups,calls

def refine(pop,question,group,groups,initial,limit,exchange):
    responses={};receipts=[]
    usage=dict(native_calls=len(initial),output_tokens=sum(len(v['tokens']) for v in initial.values()),
               prefix_tokens=sum(v['prefix_tokens'] for v in initial.values()))
    for members in groups:
        if not exchange or len(members)<=1:
            responses[members]={k:initial[k] for k in members}
            continue
        result={};calls=[]
        for owner in members:
            core=pop.cores[owner]
            own=(initial[owner]['text'],initial[owner]['terminated'])
            peers=tuple((initial[k]['text'],initial[k]['terminated']) for k in members if k!=owner)
            # Owner IDs stay in receipts, never in the language prompt.
            inputs=[dict(owner=k,initial_sha256=pin(initial[k])) for k in members if k!=owner]
            core.assert_live()
            v=validate_reply(core.refine_text(question,own,peers,limit),limit)
            core.assert_live()
            result[owner]=v
            calls.append(dict(owner=owner,own_initial_sha256=pin(initial[owner]),
                              peer_inputs=inputs,response=v))
            usage['native_calls']+=1
            usage['output_tokens']+=len(v['tokens'])
            usage['prefix_tokens']+=v['prefix_tokens']
        responses[members]=result
        receipts.append(dict(members=list(members),calls=calls))
    record=None
    if exchange:
        record=dict(contract='native-text-one-round-exchange-v1',initial=initial,
                    conditioned_interventions=receipts,
                    all_generations_before_verification=True,local_consent_learned=False,
                    central_synthesis=False,actual_recomputed_removals=True)
    return responses,record,usage
