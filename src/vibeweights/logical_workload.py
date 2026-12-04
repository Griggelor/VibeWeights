"""Deterministic uncached-equivalent work for independent frozen evaluation.

This is not timing, energy, allocator memory, FLOPs, or a scheduler.
Providers are trusted runtime code; unknown providers prevent cost claims.
Never compare unrelated native sources by assuming equal block cost.
"""
import re
from .abi import ContractError

CONTRACT='uncached-logical-native-work-v1'
COUNTERS=('native_forwards','embedding_tokens','token_block_visits','causal_pair_block_visits')

def empty():
    return {'native':{},'readout_macs':0,'unknown':[]}

def measure(pop,receipt):
    owners=receipt.get('evaluated_members',receipt['members'])
    if len(owners)!=receipt['core_calls'] or len(set(owners))!=len(owners):
        raise ContractError('workload requires frozen actual core evaluations')
    report=empty()
    for owner in owners:
        if owner not in pop.cores:raise ContractError('workload unknown owner')
        provider=getattr(pop.cores[owner],'logical_workload',None)
        if not callable(provider):
            report['unknown'].append(owner);continue
        row=provider(receipt['payload'])
        # A closed serial provider can expose multiple separately counted
        # material sources. Existing single-provider row contracts unchanged.
        if type(row) is dict and set(row)=={'components'}:
            rows=row['components']
            if type(rows) is not list or not 1<=len(rows)<=3 or any(type(v) is not dict or 'components' in v for v in rows):
                raise ContractError('workload serial components')
        else:rows=[row]
        for row in rows:
            if type(row) is dict and set(row)=={'source','segments','blocks','readout_macs','dense_macs'}:
                if (type(row['source']) is not str or not re.fullmatch('[0-9a-f]{64}',row['source']) or row['segments']!=[]
                    or row['blocks']!=0 or row['readout_macs']!=0 or type(row['dense_macs']) is not int or not 0<row['dense_macs']<2**31):
                    raise ContractError('workload dense provider contract')
                v=report['native'].setdefault(row['source'],{k:0 for k in COUNTERS})
                v['dense_macs']=v.get('dense_macs',0)+row['dense_macs'];continue
            if (type(row) is not dict or set(row) not in ({'source','segments','blocks','readout_macs'},
                    {'source','segments','blocks','readout_macs','segment_blocks'},
                    {'source','segments','blocks','readout_macs','recurrent_blocks'})
                or type(row['segments']) is not list or len(row['segments'])>8
                or any(type(n) is not int or not 1<=n<=128 for n in row['segments'])
                or type(row['blocks']) is not int or not 0<=row['blocks']<=4096
                or type(row['readout_macs']) is not int or not 0<=row['readout_macs']<=2**31
                or (row['source'] is None and (row['segments'] or row['blocks']))
                or (row['source'] is not None and (type(row['source']) is not str
                    or not re.fullmatch('[0-9a-f]{64}',row['source']) or not row['segments']))):
                raise ContractError('workload provider contract')
            depths=row.get('segment_blocks',[row['blocks']]*len(row['segments']))
            if (type(depths) is not list or len(depths)!=len(row['segments'])
                or any(type(d) is not int or not 0<=d<=4096 for d in depths)
                or ('segment_blocks' in row and (row['blocks']!=0 or row['source'] is None))):
                raise ContractError('workload segment depth contract')
            recurrent=row.get('recurrent_blocks',0)
            if type(recurrent) is not int or not 0<=recurrent<=row['blocks'] or ('recurrent_blocks' in row and row['source'] is None):
                raise ContractError('workload recurrent blocks contract')
            report['readout_macs']+=row['readout_macs']
            if row['source'] is None:continue
            n=row['segments']
            v=report['native'].setdefault(row['source'],{k:0 for k in COUNTERS})
            v['native_forwards']+=len(n)
            v['embedding_tokens']+=sum(n)
            v['token_block_visits']+=sum(k*d for k,d in zip(n,depths))
            v['causal_pair_block_visits']+=sum((d-recurrent)*k*(k+1)//2 for k,d in zip(n,depths))
            if recurrent:v['recurrent_token_visits']=v.get('recurrent_token_visits',0)+recurrent*sum(n)
    report['unknown'].sort()
    return report

def _add(a,b):
    a['readout_macs']+=b['readout_macs']
    a['unknown']=sorted(set(a['unknown'])|set(b['unknown']))
    for source,v in b['native'].items():
        x=a['native'].setdefault(source,{k:0 for k in COUNTERS})
        for k in COUNTERS:x[k]+=v[k]
        if 'recurrent_token_visits' in v:x['recurrent_token_visits']=x.get('recurrent_token_visits',0)+v['recurrent_token_visits']
        if 'dense_macs' in v:x['dense_macs']=x.get('dense_macs',0)+v['dense_macs']

def compare(pop,pairs,left,right):
    """Same frozen receipt pairs; compare per family and per source.

    Count all evaluated cores (including proposals later discarded), ignoring
    offline memo hits. No extra inference. Require no component increase;
    this is deliberately conservative, not a weighted hardware cost model.
    """
    families={};rows=[]
    for pair in pairs:
        a=measure(pop,pair[left]['receipt']);b=measure(pop,pair[right]['receipt'])
        rows.append({'family':pair['family'],left:a,right:b})
        f=families.setdefault(pair['family'],{left:empty(),right:empty()})
        _add(f[left],a);_add(f[right],b)
    known=True;ok=True
    for f in families.values():
        a,b=f[left],f[right]
        f['complete']=not a['unknown'] and not b['unknown']
        known=known and f['complete']
        f['no_increase']=(f['complete'] and b['readout_macs']<=a['readout_macs']
            and all(v[k]<=a['native'].get(source,{}).get(k,0)
                for source,v in b['native'].items() for k in COUNTERS)
            and all(v.get('recurrent_token_visits',0)<=a['native'].get(source,{}).get('recurrent_token_visits',0)
                for source,v in b['native'].items())
            and all(v.get('dense_macs',0)<=a['native'].get(source,{}).get('dense_macs',0) for source,v in b['native'].items()))
        ok=ok and f['no_increase']
    return {'contract':CONTRACT,'complete':known,'no_increase':ok,'families':families,'pairs':rows,
            'scope':'uncached equivalent counters only; not GPU performance'}
