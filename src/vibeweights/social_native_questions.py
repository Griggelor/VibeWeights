"""Directed missing-information exchange; actual native requests and replies.

Exactly two already selected members. Every request is native-generated;
the other member's response is native-generated, not supplied by an oracle.
No peer identifiers in prompts. All outputs untrusted. No permission action.
"""
from .dialogue_learning import pin,require
from .social_native_text import validate_reply

def directed(pop,question,group,groups,initial,limit):
    require(len(group)<=2,'bounded directed text protocol')
    usage=dict(native_calls=len(initial),output_tokens=sum(len(v['tokens']) for v in initial.values()),
               prefix_tokens=sum(v['prefix_tokens'] for v in initial.values()))
    responses={g:{k:initial[k] for k in g} for g in groups}
    requests={};answers={};finals={};trace=[]
    def call(owner,method,*args):
        core=pop.cores[owner];core.assert_live()
        result=validate_reply(getattr(core,method)(question,*args,limit),limit)
        core.assert_live()
        usage['native_calls']+=1;usage['output_tokens']+=len(result['tokens']);usage['prefix_tokens']+=result['prefix_tokens']
        return result
    def pair(v):return (v['text'],v['terminated'])
    if len(group)==2:
        a,b=group;other={a:b,b:a}
        for owner in group:
            requests[owner]=call(owner,'request_text',pair(initial[owner]))
            trace.append(dict(stage='request',owner=owner,peer=other[owner],own_initial_sha256=pin(initial[owner]),
                              response=requests[owner]))
        for owner in group:
            peer=other[owner]
            # Do not send the answer to the original question or the other
            # member's initial proposal. Only the actual focused request.
            answers[owner]=call(owner,'answer_request',pair(requests[peer]))
            trace.append(dict(stage='answer',owner=owner,peer=peer,request_sha256=pin(requests[peer]),
                              response=answers[owner]))
        for owner in group:
            peer=other[owner]
            finals[owner]=call(owner,'resolve_text',pair(initial[owner]),pair(requests[owner]),pair(answers[peer]))
            trace.append(dict(stage='resolve',owner=owner,peer=peer,own_initial_sha256=pin(initial[owner]),
                              request_sha256=pin(requests[owner]),answer_sha256=pin(answers[peer]),response=finals[owner]))
        responses[tuple(group)]=finals
    # A singleton has no peer. Its actual original response is its removal
    # counterfactual, with no request or reply fabricated.
    return responses,dict(contract='native-text-directed-questions-v1',initial=initial,trace=trace,
                           all_generations_before_verification=True,local_consent_learned=False,
                           central_synthesis=False,actual_recomputed_removals=True),usage
