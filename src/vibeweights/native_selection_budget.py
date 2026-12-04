"""Explicit bounded native selection evaluator for independent CPU owners.

The existing selection report/event journal remains authoritative. This
trusted-host wrapper does not change learning, membership, selection
criteria or residency state. It admits no new material. During an archived
owner's evaluation it may temporarily reconstruct that owner, only after
conservative preflight of the full retained set plus that owner for every
case. Weight cap is owned persistent payload, not physical peak. Work and
named-buffer budgets apply per actual frozen intervention, not to the total
suite or verifier. Exclusive synchronous host ownership is required.
"""
from .abi import ContractError
from .environment import identifier
from .social_learning import SocialPopulation
from .social_selection import evaluate_selection,_source
from .graph_native_core import GraphNativeCore
from .looped_wsp_social import LoopedPortCore
from .native_resources import plan_native_resources
from .native_work_budget import normalize as work_limits,check as check_work
from .native_buffer_budget import normalize as buffer_limits,check as check_buffers


def require(ok,why):
    if not ok:raise ContractError(why)


def _provider(core):
    if type(core) is GraphNativeCore:
        return core,core.required_weight_bytes,core.resident_weight_bytes
    require(type(core) is LoopedPortCore,"native selection unsupported provider")
    kernel=core._kernel
    return kernel,kernel.required_weight_bytes,kernel.parameter_bytes


def evaluate_native_selection(pop,session,owner,cases,*,dependencies_clear,weight_budget_bytes,
                              work_budget,buffer_budget,proposal_policy="learned-deference-v2",recall=True):
    """Actual matched include/exclude evidence, with explicit CPU limits.

    The retained owners must already be prepared and archived owners cold.
    One independent archived target may be loaded for diagnostic evaluation
    and is restored to cold residency even on a failed oracle/guard. No
    selection event is applied here. Shared native groups are deliberately
    refused by this first bounded contract.
    """
    identifier(session);identifier(owner)
    require(type(pop) is SocialPopulation and not pop.db.in_transaction and owner in pop.cores and
        pop.reference_abi=="signed-binary-multiport-v1" and pop.experimental_policy=="blind-fragment-v1" and
        pop.credit_policy=="isolated-activation-v2" and pop.output_width==3,
        "native selection managed additive population")
    require(type(dependencies_clear) is bool and type(recall) is bool and type(cases) in (tuple,list)
        and 8<=len(cases)<=128,"native selection case contract")
    require(type(weight_budget_bytes) is int and 0<=weight_budget_bytes<2**63,"native selection weight cap")
    work=work_limits(work_budget);buffers=buffer_limits(buffer_budget)
    source=_source(pop,session)
    archived=set((source["residency"] or {}).get("archived",[]))
    providers={k:_provider(c) for k,c in pop.cores.items()}
    require(len({id(p[0]) for p in providers.values()})==len(providers) and
        all(str(p[0].device)=="cpu" for p in providers.values()),"native selection independent CPU providers")
    plan=plan_native_resources(pop,session)
    require(not plan["unmanaged"] and set(plan["devices"])=={"cpu"} and plan["source"]==source,
        "native selection resource source")
    resident={k:p[2]() for k,p in providers.items()}
    require(all(resident[k]==(0 if k in archived else p[1]) for k,p in providers.items()),
        "native selection explicit retained preparation")
    eligible=sorted((set(providers)-archived)|{owner})
    required=sum(providers[k][1] for k in eligible)
    require(required<=weight_budget_bytes,"native selection weight budget exceeded")
    # Conservative suite preflight before temporary allocation or any
    # diagnostic forward. No attempt to choose a cheaper coalition.
    for c in cases:
        require(type(c) is dict and set(c)=={"family","impulse","payload","oracle","oracle_id","seed"}
            and callable(c["oracle"]),"native selection case contract")
        check_work(pop,c["payload"],eligible,work)
        check_buffers(pop,c["payload"],eligible,buffers)
    temporary=owner in archived
    try:
        if temporary:pop.cores[owner].assert_admission(pop._cooperation,session,pop.output_width)
        require(sum(p[2]() for p in providers.values())==required,"native selection diagnostic residency")
        report=evaluate_selection(pop,session,owner,cases,dependencies_clear=dependencies_clear,
            proposal_policy=proposal_policy,recall=recall,native_work_budget=work,native_buffer_budget=buffers)
    finally:
        if temporary:providers[owner][0].release_weights()
    require(_source(pop,session)==source and {k:p[2]() for k,p in providers.items()}==resident,
        "native selection preserved live source/residency")
    return {"contract":"bounded-native-selection-evaluation-v1","report":report,
        "weight_budget_bytes":weight_budget_bytes,"diagnostic_owned_bytes":required,
        "temporary_owner":owner if temporary else None,"residency_restored":True}
