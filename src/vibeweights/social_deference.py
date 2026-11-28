"""Bounded local alternative memory from actual co-evaluated proposals.

No competence labels or oracle-guided selection. A historical association
permits a voluntary pre-forward yield, not proof of equivalence on new input.
"""
import json
from itertools import combinations
from .qwen3_fragments import _hash
from .abi import ContractError
from . import social_revisions

POLICY='learned-deference-v2'
WINDOW=128
MIN_DISTINCT=3


def negotiate(db,chain,session,episode,impulse,members,*,seed,oracle_id,all_active=False):
    """Simulate peer-local pairwise yielding using a shared public ticket.

    Only actual historical co-evaluations in learning-enabled v2 episodes
    may contribute. Require three distinct verified inputs with identical
    nonzero outputs and no observed disagreement in the bounded window.
    A yielding peer must name a retained peer; no transitive assumptions.
    """
    retained=set(members)
    transcript={'contract':POLICY,'window':WINDOW,'min_distinct':MIN_DISTINCT,
                'scanned':0,'pairs':[],'yielded':[],'events':[],'bypassed':all_active}
    if all_active or len(members)<2:return retained,transcript
    pairs={tuple(p):{'agree':{},'disagree':{}} for p in combinations(sorted(members),2)}
    rows=db.execute('SELECT episode,spec_sha,receipt,receipt_sha FROM social_episodes_v1 '
                    'WHERE session=? ORDER BY rowid DESC LIMIT ?',(session,WINDOW)).fetchall()
    transcript['scanned']=len(rows)
    for ep,sha,raw,digest in rows:
        rec=json.loads(raw)
        if (_hash(rec)!=digest or rec.get('spec_sha256')!=sha or rec.get('session')!=session
            or rec.get('episode')!=ep or rec.get('contract')!='social-episodes-v1'):
            raise ContractError('deference history integrity')
        if rec.get('alternative_learning') is not True or rec.get('impulse')!=list(impulse) or rec.get('oracle_id')!=oracle_id:
            continue
        old,_=social_revisions.historical(chain,rec)
        proposals=rec.get('proposal_coordination',{}).get('evaluated',{})
        current=chain[-1][0]['cores']
        for (a,b),observed in pairs.items():
            if (a not in proposals or b not in proposals or old['cores'].get(a)!=current[a]
                or old['cores'].get(b)!=current[b]):continue
            key=_hash(rec['payload'])
            source={'episode':ep,'receipt_sha256':digest,'input_sha256':key}
            va,vb=proposals[a],proposals[b]
            if va!=vb:observed['disagree'].setdefault(key,source)
            elif any(va) and rec['verified'] is True:
                observed['agree'].setdefault(key,source)
    eligible=set()
    for (a,b),observed in pairs.items():
        accept=len(observed['agree'])>=MIN_DISTINCT and not observed['disagree']
        transcript['pairs'].append({'peers':[a,b],'agree':list(observed['agree'].values()),
            'disagree':list(observed['disagree'].values()),'eligible':accept})
        if accept:eligible.add((a,b))
    # Ticket is an ordering convention, not a competence ranking. Each peer
    # considers only its own pair evidence and already-retained neighbors.
    def ticket(k):return (_hash([POLICY,seed,session,episode,k]),k)
    retained=set()
    for owner in sorted(members,key=ticket):
        peers=[k for k in retained if tuple(sorted((owner,k))) in eligible]
        if peers:
            peer=min(peers,key=ticket)
            transcript['yielded'].append(owner)
            transcript['events'].append({'kind':'EXPERIENTIAL_YIELD','owner':owner,'peer':peer})
        else:retained.add(owner)
    return retained,transcript
