"""Technical cold-exposure lottery, not a competence or fitness rank."""
import json
import random
from .abi import ContractError
from .qwen3_fragments import _hash
from . import social_revisions

POLICY='distinct-exposure-v1'
HETEROGENEOUS_POLICY='heterogeneous-distinct-exposure-v2'
LIMIT=32
WINDOW=4096

def choose_cold(pop,session,chain,available,payload,seed,episode,slots,*,policy=POLICY):
    """Replace at most one already budgeted shot for a blind candidate
    with fewer than LIMIT distinct actual learning evaluations on unseen
    payloads. Bounded history, no verifier outcome or task label in lottery.
    """
    from .blind_fragment import BlindFragmentCore
    if policy not in (POLICY,HETEROGENEOUS_POLICY):raise ContractError('cold exposure policy')
    types=(BlindFragmentCore,)
    if policy==HETEROGENEOUS_POLICY:
        from .looped_wsp_social import LoopedPortCore
        from .olmicro_social import OlmicroPortCore
        types+=(LoopedPortCore,OlmicroPortCore)
    record={'policy':policy,'limit':LIMIT,'window':WINDOW,'slots':slots,
            'requests':[],'selected':None,'truncated':False}
    if not slots:return record
    owners={k:pop.identities[k] for k in available if isinstance(pop.cores[k],types)}
    if not owners:return record
    seen={k:set() for k in owners};current=_hash(list(payload))
    rows=pop.db.execute('SELECT episode,spec_sha,receipt,receipt_sha FROM social_episodes_v1 WHERE session=? ORDER BY rowid DESC LIMIT ?',(session,WINDOW+1)).fetchall()
    record['truncated']=len(rows)>WINDOW
    for ep,spec_sha,raw,sha in rows[:WINDOW]:
        r=json.loads(raw)
        if (_hash(r)!=sha or r['spec_sha256']!=spec_sha or r['session']!=session or r['episode']!=ep or r['contract']!='social-episodes-v1'):
            raise ContractError('cold exposure receipt integrity')
        if 'selection_intervention' in r or not r.get('updates'):continue
        evaluated=set(r.get('evaluated_members',r['members']))&set(owners)
        if not evaluated:continue
        spec,_=social_revisions.historical(chain,r)
        learned={v['owner'] for v in r['updates'] if not v['peer']}
        for k in evaluated&learned:
            if spec['cores'].get(k)!=owners[k]:raise ContractError('cold exposure identity')
            seen[k].add(_hash(r['payload']))
    record['requests']=[{'owner':k,'distinct_evaluations':len(seen[k])}
        for k in sorted(owners) if len(seen[k])<LIMIT and current not in seen[k]]
    if record['requests']:
        record['selected']=random.Random(_hash([POLICY,seed,session,episode])).choice(record['requests'])['owner']
    return record
