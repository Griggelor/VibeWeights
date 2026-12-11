"""Conservative source-correlation components, not independent evidence counts.

All historical evidence events for one revision contribute links even when
the requested output is filtered. Historical source revisions remain
available, and a revoked bridge never creates artificial independence.
"""
from .abi import ContractError


def correlated_groups(ledger, access, scope, events, selected, live, *, max_lineage):
    parents={}
    sizes={}
    def find(node):
        if node not in parents:
            parents[node]=node
            sizes[node]=1
        root=node
        while parents[root]!=root:
            root=parents[root]
        while node!=root:
            nxt=parents[node]
            parents[node]=root
            node=nxt
        return root
    def union(a,b):
        a,b=find(a),find(b)
        if a==b:return
        if sizes[a]<sizes[b]:a,b=b,a
        parents[b]=a
        sizes[a]+=sizes[b]
    pending=[]
    for event in events:
        rid=event.evidence_revision
        union(('revision',rid),('group',event.evidence_group))
        pending.append(rid)
    seen=set()
    while pending:
        rid=pending.pop()
        if rid in seen:continue
        if len(seen)>=max_lineage:
            raise ContractError('experience correlation lineage budget exceeded')
        rec=ledger.read(rid,access)
        if rec.scope not in ('global',scope):
            raise ContractError('experience correlation source scope')
        seen.add(rid)
        node=('revision',rid)
        # Exact source identifier and logical revision identity are conservative
        # correlation hints. They are NOT claims of statistical dependence.
        union(node,('source',rec.source))
        union(node,('key',rec.scope,rec.key))
        for parent in rec.parents:
            union(node,('revision',parent))
            if parent not in seen:pending.append(parent)
    def counts(mapping):
        return {k:len({find(('revision',rid)) for rid in ids}) for k,ids in mapping.items()}
    return {'contract':'source-correlation-v1',
            'historical_component_counts':counts(selected),
            'live_evidence_component_counts':counts(live),
            'lineage_revisions_scanned':len(seen),
            'independent_evidence_count':None}
