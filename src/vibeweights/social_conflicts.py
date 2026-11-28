"""Historical bilateral conflict yielding; no current oracle access.

Only exactly matching conflicting proposal pairs on the same numeric impulse,
with independent past singleton verification, can support a direct yield.
No transitive dominance, general semantic inference or population ranking.
"""
import json
from .qwen3_fragments import _hash
from .abi import ContractError
from . import social_revisions

POLICY='historical-conflicts-v3'
WINDOW=128
MIN_DISTINCT=3


def resolve(db,chain,session,impulse,committed,coordination,*,oracle_id):
    """Use only previously committed learning-enabled conflict receipts."""
    prior_conflicts=coordination['conflicts']
    trace={'contract':POLICY,'window':WINDOW,'min_distinct':MIN_DISTINCT,
           'scanned':0,'pairs':[],'yielded':[],'events':[],'initial_conflicts':prior_conflicts}
    if not prior_conflicts:return committed,coordination,trace
    def support(v):return tuple(i for i,x in enumerate(v) if x!=0)
    # Restrict to competing claims over exactly the same nonzero support.
    pairs={tuple(sorted((a,b))):{'wins':{a:{},b:{}},'ambiguous':{}}
           for a,b in prior_conflicts if support(committed[a])==support(committed[b])}
    if not pairs:return committed,coordination,trace
    rows=db.execute('SELECT episode,spec_sha,receipt,receipt_sha FROM social_episodes_v1 '
                    'WHERE session=? ORDER BY rowid DESC LIMIT ?',(session,WINDOW)).fetchall()
    trace['scanned']=len(rows)
    current=chain[-1][0]['cores']
    for ep,sha,raw,digest in rows:
        rec=json.loads(raw)
        if (_hash(rec)!=digest or rec.get('spec_sha256')!=sha or rec.get('session')!=session
            or rec.get('episode')!=ep or rec.get('contract')!='social-episodes-v1'):
            raise ContractError('conflict history integrity')
        if rec.get('conflict_learning') is not True or rec.get('impulse')!=list(impulse) or rec.get('oracle_id')!=oracle_id:
            continue
        old,_=social_revisions.historical(chain,rec)
        evaluated=rec.get('proposal_coordination',{}).get('evaluated',{})
        solo=rec.get('isolated_activation',{}).get('solo',{})
        for (a,b),observed in pairs.items():
            if (a in rec.get('shot_recall',{}).get('exploratory_members',rec['shot_ids'])
                or b in rec.get('shot_recall',{}).get('exploratory_members',rec['shot_ids']) or a not in solo or b not in solo
                or old['cores'].get(a)!=current[a] or old['cores'].get(b)!=current[b]
                or evaluated.get(a)!=committed[a] or evaluated.get(b)!=committed[b]):continue
            av,bv=solo[a]['verified'],solo[b]['verified']
            if type(av) is not bool or type(bv) is not bool:
                raise ContractError('conflict singleton evidence')
            key=_hash(rec['payload'])
            source={'episode':ep,'receipt_sha256':digest,'input_sha256':key}
            owner=(a if av else b) if av!=bv else 'ambiguous'
            (observed['ambiguous'] if av==bv else observed['wins'][owner]).setdefault(key,source)
    edges=set()
    for (a,b),obs in pairs.items():
        winner=None
        if not obs['ambiguous']:
            if len(obs['wins'][a])>=MIN_DISTINCT and not obs['wins'][b]:winner=a
            elif len(obs['wins'][b])>=MIN_DISTINCT and not obs['wins'][a]:winner=b
        trace['pairs'].append({'peers':[a,b],'proposals':[committed[a],committed[b]],
            'support':{a:list(obs['wins'][a].values()),b:list(obs['wins'][b].values())},
            'ambiguous':list(obs['ambiguous'].values()),'winner':winner})
        if winner is not None:edges.add((b if winner==a else a,winner))
    # A peer can yield only to a direct winner that is not itself yielding.
    # Cycles or ambiguous multi-party chains stay unresolved.
    losers={a for a,_ in edges}
    for owner in sorted(losers):
        winners=sorted(b for a,b in edges if a==owner and b not in losers)
        if not winners:continue
        trace['yielded'].append(owner)
        trace['events'].append({'kind':'HISTORICAL_CONFLICT_YIELD','owner':owner,'peer':winners[0]})
    keep={k:v for k,v in committed.items() if k not in trace['yielded']}
    remaining=[[a,b] for a,b in prior_conflicts if a in keep and b in keep]
    # Preserve the initial detection transcript, but unresolved means final.
    events=[e for e in coordination['events'] if e['kind']!='UNRESOLVED_OVERLAP']
    events.extend(trace['events'])
    events.extend({'kind':'UNRESOLVED_OVERLAP','owner':a,'peer':b} for a,b in remaining)
    return keep,{**coordination,'conflicts':remaining,'events':events},trace
