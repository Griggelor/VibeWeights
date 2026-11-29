"""Exact local composite alternatives on the bounded signed-vector ABI."""
from .qwen3_fragments import _hash
from .abi import ContractError

POLICY='composite-alternatives-v1'

def negotiate(proposals,shots,*,seed,session,episode):
    """One unambiguous wide proposal vs a disjoint exact partition.

    Uses only actual proposals, no oracle, lineage, score, or ideal group.
    Ambiguous components are untouched. No new forwards or assessments.
    """
    if len(proposals)>32:raise ContractError('composite proposal budget')
    shots=set(shots)
    groups={}
    for owner,v in sorted(proposals.items()):
        if any(v):groups.setdefault(tuple(v),[]).append(owner)
    vectors=sorted(groups)
    support={v:{i for i,x in enumerate(v) if x} for v in vectors}
    remaining=set(vectors);keep=dict(proposals);records=[];events=[]
    while remaining:
        component={min(remaining)};front=set(component)
        while front:
            v=front.pop()
            new={u for u in remaining-component if support[u]&support[v]}
            component.update(new);front.update(new)
        remaining-=component
        if not 3<=len(component)<=5:continue
        if any(any(x not in (-1.,0.,1.) for x in v) for v in component):continue
        options=[]
        for wide in sorted(component):
            pieces=sorted(component-{wide})
            used=set();valid=True
            for v in pieces:
                if used&support[v]:valid=False;break
                used.update(support[v])
            if not valid or used!=support[wide]:continue
            if tuple(sum(v[i] for v in pieces) for i in range(len(wide)))!=wide:continue
            options.append((wide,pieces))
        if len(options)!=1:continue
        wide,pieces=options[0]
        normal=lambda v:any(k not in shots for k in groups[v])
        # Do not let a shot introduce new coordinates outside established
        # proposals. A whole normal alternative must exist if any normal
        # proposal participates; all-shot components may also negotiate.
        any_normal=any(normal(v) for v in component)
        wide_normal=normal(wide);pieces_normal=all(normal(v) for v in pieces)
        if any_normal and not (wide_normal or pieces_normal):continue
        def ticket(vs):
            return _hash([POLICY,seed,session,episode,[list(v) for v in vs]])
        chosen='wide' if ticket([wide])<ticket(pieces) else 'pieces'
        lost=pieces if chosen=='wide' else [wide]
        kept=[wide] if chosen=='wide' else pieces
        for v in lost:
            for owner in groups[v]:
                del keep[owner]
                events.append({'kind':'COMPOSITE_YIELD','owner':owner,'peer':None})
        records.append({'wide':{'vector':list(wide),'owners':groups[wide]},
            'pieces':[{'vector':list(v),'owners':groups[v]} for v in pieces],
            'chosen':chosen,'retained_classes':[list(v) for v in kept],
            'wide_normal':wide_normal,'pieces_normal':pieces_normal})
    return keep,{'contract':POLICY,'components':records,'events':events}
