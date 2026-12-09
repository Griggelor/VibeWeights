"""Opt-in counterfactual peer credit for exact-alternatives coordination.

Only already evaluated contributions are used. No new expert calls or
oracle-guided participation. Re-run the same deterministic coordination
after removing one evaluated peer, rather than subtracting a representative
from the already reduced group.
"""
import math
from . import social_proposals

POLICY='coordinated-counterfactual-v1'


def evaluate(evaluated,shots,committed,full,total,assess,*,seed,session,episode):
    """Return post-execution evidence, not a selection decision.

    Peer credit is based on co-exposure, not proof that a particular
    invitation caused a result. Positive requires verified necessity of
    both participants; negative requires verified removal and either
    a harmful peer or a redundant overlapping contribution. Unknown
    or unsuccessful comparisons never become negative competence credit.
    """
    removals={}
    for peer in sorted(evaluated):
        remaining={k:v for k,v in evaluated.items() if k!=peer}
        reduced,trace=social_proposals.coordinate(remaining,set(shots)-{peer},
            seed=seed,session=session,episode=episode)
        candidate=[math.fsum(v[i] for v in reduced.values()) for i in range(len(total))]
        result=assess(candidate)
        result={**result,'verified':result['verified'] and not trace['conflicts']}
        removals[peer]={'candidate':candidate,'assessment':result,
                        'members':sorted(reduced),'conflicts':trace['conflicts']}
    edges=[]
    for owner in sorted(evaluated):
        for peer in sorted(set(evaluated)-{owner}):
            a,b=evaluated[owner],evaluated[peer]
            # Do not train peer edges from a zero/non-contributing owner.
            if not any(a):continue
            ro,rp=removals[owner],removals[peer]
            owner_needed=not ro['assessment']['verified']
            peer_needed=not rp['assessment']['verified']
            reward=None;reason=None
            if (full['verified'] and owner in committed and peer in committed
                and owner_needed and peer_needed):
                reward=1.;reason='VERIFIED_BOTH_NEEDED'
            elif rp['assessment']['verified'] and owner in rp['members']:
                if not full['verified']:
                    # Counterfactual resolves an observed failure; no
                    # negative reward for mere failed exploration.
                    reward=-1.;reason='VERIFIED_REMOVAL_REPAIRS'
                elif rp['candidate']==total and any(x!=0 and y!=0 for x,y in zip(a,b)):
                    # Includes an identical alternative or withdrawn
                    # overlap. Penalize the edge, never the core itself.
                    reward=-1.;reason='VERIFIED_OVERLAP_REDUNDANT'
            if reward is not None:
                edges.append({'owner':owner,'peer':peer,'reward':reward,'reason':reason})
    return {'contract':POLICY,'removals':removals,'edges':edges,
            'oracle_calls':len(removals),'native_calls':0}
