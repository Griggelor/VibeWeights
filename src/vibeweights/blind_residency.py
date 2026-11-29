"""Physical reference release for the blind native fragment provider.

One trusted owner per pool, idle episode boundaries only. Independent
selection is the authority; this module never decides who is useful.
"""
from .abi import ContractError
from .blind_fragment import BlindFragmentCore
from .social_selection import _source,apply_selection
from .social_learning import SocialPopulation

def trim_blind_residency(pop,session):
    if not isinstance(pop,SocialPopulation) or pop.db.in_transaction:
        raise ContractError('blind residency requires idle population')
    source=_source(pop,session);archived=set((source['residency'] or {}).get('archived',[]))
    pools={}
    for core in pop.cores.values():
        if isinstance(core,BlindFragmentCore):pools.setdefault(core.pool,[]).append(core)
    reports=[]
    for pool,cores in pools.items():
        before=sum(c.adapter_bytes() for c in cores)
        active=[c for c in cores if c.id not in archived]
        dropped=[]
        for c in cores:
            if c.id in archived:
                if c.adapter_bytes():dropped.append(c.id)
                c.release_adapter()
        native=pool.trim([c.m['plan'] for c in active])
        reports.append({'owners':sorted(c.id for c in cores),'archived':sorted(c.id for c in cores if c.id in archived),
            'active':sorted(c.id for c in active),'native':native,'released_adapters':sorted(dropped),
            'adapter_before_bytes':before,'adapter_after_bytes':sum(c.adapter_bytes() for c in cores)})
    return {'state':source['residency'],'pools':reports,
        'before_bytes':sum(v['native']['before_bytes']+v['adapter_before_bytes'] for v in reports),
        'after_bytes':sum(v['native']['after_bytes']+v['adapter_after_bytes'] for v in reports),
        'scope':'owned tensor payload only; not allocator VRAM or process memory'}

def apply_and_trim(pop,session,report_id,*,expected_revision):
    """Persist selection first; reference release is idempotently retryable."""
    state=apply_selection(pop,session,report_id,expected_revision=expected_revision)
    return {'state':state,'residency':trim_blind_residency(pop,session)}
