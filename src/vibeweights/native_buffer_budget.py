"""Named logical buffer budgets, not allocator or physical peak limits.

Optional episode guard is scoped to one synchronous native expert call.
The plan is checked before all expert forwards, and each actual named
allocation boundary must match its predicted byte count and order.
"""
from contextlib import contextmanager
from contextvars import ContextVar
import re
from .abi import ContractError

POLICY="native-buffer-budget-v1"
NAMES=("Qwen explicit mask buffers","Olmicro prospective state","Olmicro state transition","LoopedWSP K/V cache")
POLICY_V2="native-buffer-budget-v2"
Q8_WORKSPACE="Q8 linear explicit workspace"
NAMES_V2=(*NAMES,Q8_WORKSPACE)
POLICY_V3="native-buffer-budget-v3"
GRAPH_WORKSPACE="Graph explicit workspace"
NAMES_V3=(*NAMES_V2,GRAPH_WORKSPACE)

def _names(policy):
    if policy==POLICY:return NAMES
    if policy==POLICY_V2:return NAMES_V2
    if policy==POLICY_V3:return NAMES_V3
    raise ContractError("native buffer episode budget contract")
_ACTIVE=ContextVar("native_buffer_guard",default=None)

def _valid_bytes(x):return type(x) is int and 0<=x<2**63

def require_bytes(name,required,limit):
    if not _valid_bytes(required):raise ContractError(name+" byte accounting")
    if limit is not None:
        if not _valid_bytes(limit):raise ContractError(name+" budget contract")
        if required>limit:raise ContractError(name+" budget exceeded")
    active=_ACTIVE.get()
    if active is not None:
        expected,index=active
        if index>=len(expected) or expected[index]!=[name,required]:
            raise ContractError("native buffer planned/actual boundary mismatch")
        _ACTIVE.set((expected,index+1))

@contextmanager
def execution_scope(expected):
    if _ACTIVE.get() is not None:raise ContractError("nested native buffer guard")
    token=_ACTIVE.set((expected,0))
    try:
        yield
        if _ACTIVE.get()[1]!=len(expected):raise ContractError("native buffer missing allocation boundary")
    finally:_ACTIVE.reset(token)

def normalize(budget):
    if type(budget) is not dict or set(budget)!={"contract","devices"} or budget["contract"] not in (POLICY,POLICY_V2,POLICY_V3) or type(budget["devices"]) is not dict or len(budget["devices"])>32:
        raise ContractError("native buffer episode budget contract")
    names=_names(budget["contract"]);result={}
    for device,caps in budget["devices"].items():
        if type(device) is not str or (device!="cpu" and not re.fullmatch(r"cuda:(0|[1-9][0-9]*)",device)) or type(caps) is not dict or set(caps)!=set(names) or any(not _valid_bytes(v) for v in caps.values()):
            raise ContractError("native buffer device caps")
        result[device]={k:caps[k] for k in names}
    return {"contract":budget["contract"],"devices":dict(sorted(result.items()))}

def plan(pop,payload,owners,*,policy=None):
    """Read-only ordered boundaries; v1 remains byte-for-byte unchanged for FP32."""
    if policy is not None:_names(policy)
    if type(owners) is not list or owners!=sorted(set(owners)) or len(owners)>32:
        raise ContractError("native buffer owners")
    rows={};maxima={};has_q8=False;has_graph=False
    for owner in owners:
        if owner not in pop.cores:raise ContractError("native buffer owner")
        provider=getattr(pop.cores[owner],"named_buffer_requirements",None)
        if not callable(provider):raise ContractError("native buffer unknown provider")
        row=provider(payload)
        if type(row) is not dict or set(row)!={"device","boundaries"}:raise ContractError("native buffer provider contract")
        d=row["device"];bounds=row["boundaries"]
        if type(d) is not str or (d!="cpu" and not re.fullmatch(r"cuda:(0|[1-9][0-9]*)",d)) or type(bounds) is not list or len(bounds)>1024:
            raise ContractError("native buffer provider contract")
        caps=maxima.setdefault(d,dict.fromkeys(NAMES_V3,0))
        for pair in bounds:
            if type(pair) is not list or len(pair)!=2 or pair[0] not in NAMES_V3 or not _valid_bytes(pair[1]):
                raise ContractError("native buffer provider boundary")
            if pair[0]==Q8_WORKSPACE:has_q8=True
            if pair[0]==GRAPH_WORKSPACE:has_graph=True
            caps[pair[0]]=max(caps[pair[0]],pair[1])
        rows[owner]={"device":d,"boundaries":[list(p) for p in bounds]}
    if policy==POLICY and has_q8:raise ContractError("Q8 execution requires native-buffer-budget-v2")
    if policy in (POLICY,POLICY_V2) and has_graph:raise ContractError("graph execution requires native-buffer-budget-v3")
    selected=policy or (POLICY_V3 if has_graph else POLICY_V2 if has_q8 else POLICY)
    if selected==POLICY and any(len(r["boundaries"])>64 for r in rows.values()):
        raise ContractError("native buffer provider contract")
    names=_names(selected)
    return {"owners":owners,"rows":rows,"max_per_named_buffer":{d:{k:c[k] for k in names} for d,c in maxima.items()}}

def check(pop,payload,owners,budget):
    limits=normalize(budget);planned=plan(pop,payload,owners,policy=limits["contract"])
    for d,caps in planned["max_per_named_buffer"].items():
        if d not in limits["devices"]:raise ContractError("native buffer missing device")
        for name,value in caps.items():
            require_bytes(name,value,limits["devices"][d][name])
    return {"contract":limits["contract"],"limits":limits,**planned}

def exact_test_budget(pop,payload,owners):
    caps=plan(pop,payload,owners)["max_per_named_buffer"]
    policy=POLICY_V3 if any(GRAPH_WORKSPACE in c for c in caps.values()) else POLICY_V2 if any(Q8_WORKSPACE in c for c in caps.values()) else POLICY
    return normalize({"contract":policy,"devices":caps})

def contribute(core,payload,guard):
    if guard is None:return core.contribute(payload)
    with execution_scope(guard["rows"][core.id]["boundaries"]):
        return core.contribute(payload)
