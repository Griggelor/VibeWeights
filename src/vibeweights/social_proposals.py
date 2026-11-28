"""Exact proposal coordination for the bounded numeric reference ABI.

Not semantic similarity, a competence router or oracle-guided search. Peers
exchange actual proposals. Identical nonzero vectors are interchangeable
within this episode; conflicting overlaps are not added blindly.
"""
from .qwen3_fragments import _hash
from .abi import ContractError

POLICY='exact-alternatives-v1'


def coordinate(proposals,shots,*,seed,session,episode):
    """Return committed contributions and an auditable local protocol transcript.

    Equal vectors elect a representative by an episode-scoped public ticket.
    No expertise, identity preference, score, label or oracle result is used.
    Unequal overlapping normal proposals remain unresolved; shot-only conflicts
    withdraw against normal proposals. Nonoverlapping proposals remain additive.
    """
    shots=set(shots)
    groups={}
    for owner,v in sorted(proposals.items()):
        groups.setdefault(tuple(v),[]).append(owner)
    classes=[];events=[]
    for vector,owners in groups.items():
        # Zero is not a resource claim; preserve each original zero contribution.
        if not any(vector):
            for owner in owners:
                classes.append({'vector':list(vector),'owners':[owner],'representative':owner,'normal':owner not in shots})
            continue
        def ticket(owner):return (_hash([POLICY,seed,session,episode,list(vector),owner]),owner)
        winner=min(owners,key=ticket)
        classes.append({'vector':list(vector),'owners':owners,'representative':winner,
                        'normal':any(k not in shots for k in owners)})
        for owner in owners:
            if owner!=winner:events.append({'kind':'ALTERNATIVE_YIELD','owner':owner,'peer':winner})
    def overlaps(a,b):return any(x!=0 and y!=0 for x,y in zip(a['vector'],b['vector']))
    # Only shot-only classes withdraw from incompatible established proposals.
    # An equal shot can represent the established proposal class.
    suppressed=set()
    for a in classes:
        if a['normal']:continue
        for b in classes:
            if b['normal'] and overlaps(a,b):
                suppressed.add(a['representative'])
                events.append({'kind':'SHOT_WITHDRAW','owner':a['representative'],'peer':b['representative']})
                break
    active=[a for a in classes if a['representative'] not in suppressed]
    conflicts=[]
    for i,a in enumerate(active):
        for b in active[i+1:]:
            if overlaps(a,b):
                conflicts.append([a['representative'],b['representative']])
                events.append({'kind':'UNRESOLVED_OVERLAP','owner':a['representative'],'peer':b['representative']})
    committed={a['representative']:list(a['vector']) for a in active}
    return committed,{'contract':POLICY,'classes':classes,'events':events,
                      'conflicts':conflicts,'withdrawn_shots':sorted(suppressed)}
