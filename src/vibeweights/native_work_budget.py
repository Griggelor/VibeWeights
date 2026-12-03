"""Opt-in pre-execution native work budget for a fixed proposed coalition.

Use uncached logical counters per source, never compare unrelated sources
as equivalent compute. Count all planned forwards including local shadow
probes, even when later discarded. No model execution or oracle in planning.
A refusal aborts the complete episode rather than rank or reroute experts.
Not a physical memory, FLOP, time or energy cap.
"""
import re
from .abi import ContractError
from .logical_workload import measure,COUNTERS

POLICY="native-work-budget-v1"
POLICY_V2="native-work-budget-v2"
LIMITS=(*COUNTERS,"recurrent_token_visits")

def _limit(x):
    return type(x) is int and 0<=x<2**63

def normalize(budget):
    if (type(budget) is not dict or set(budget)!={"contract","core_calls","readout_macs","native"}
        or budget["contract"] not in (POLICY,POLICY_V2) or not _limit(budget["core_calls"]) or budget["core_calls"]>32
        or not _limit(budget["readout_macs"]) or type(budget["native"]) is not dict or len(budget["native"])>32):
        raise ContractError("native work budget contract")
    keys=LIMITS+("dense_macs",) if budget["contract"]==POLICY_V2 else LIMITS
    out={}
    for source,caps in sorted(budget["native"].items(),key=lambda item:str(item[0])):
        if (type(source) is not str or not re.fullmatch("[0-9a-f]{64}",source)
            or type(caps) is not dict or set(caps)!=set(keys) or any(not _limit(x) for x in caps.values())):
            raise ContractError("native work budget source caps")
        out[source]={key:caps[key] for key in keys}
    return {"contract":budget["contract"],"core_calls":budget["core_calls"],"readout_macs":budget["readout_macs"],"native":out}

def check(pop,payload,owners,budget):
    budget=normalize(budget)
    if type(owners) is not list or owners!=sorted(set(owners)):
        raise ContractError("native work budget owners")
    if len(owners)>budget["core_calls"]:raise ContractError("native work budget exceeded: core calls")
    work=measure(pop,{"members":owners,"core_calls":len(owners),"payload":payload})
    if work["unknown"]:raise ContractError("native work budget unknown providers")
    if work["readout_macs"]>budget["readout_macs"]:raise ContractError("native work budget exceeded: readout MACs")
    keys=LIMITS+("dense_macs",) if budget["contract"]==POLICY_V2 else LIMITS
    if budget["contract"]==POLICY and any(v.get("dense_macs",0) for v in work["native"].values()):raise ContractError("graph execution requires native-work-budget-v2")
    for source,counts in work["native"].items():
        if source not in budget["native"]:raise ContractError("native work budget missing source")
        for key in keys:
            if counts.get(key,0)>budget["native"][source][key]:
                raise ContractError("native work budget exceeded: "+source+" "+key)
    return {"contract":budget["contract"],"limits":budget,"owners":owners,"planned":work}

def exact_test_budget(pop,payload,owners):
    """Derive exact diagnostic caps for a predetermined test set only."""
    work=measure(pop,{"members":owners,"core_calls":len(owners),"payload":payload})
    if work["unknown"]:raise ContractError("native work budget unknown providers")
    policy=POLICY_V2 if any(v.get("dense_macs",0) for v in work["native"].values()) else POLICY
    keys=LIMITS+("dense_macs",) if policy==POLICY_V2 else LIMITS
    return normalize({"contract":policy,"core_calls":len(owners),"readout_macs":work["readout_macs"],
                      "native":{source:{k:v.get(k,0) for k in keys} for source,v in work["native"].items()}})
