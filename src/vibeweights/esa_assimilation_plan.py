"""Strict frozen native-assimilation plan readback and explicit arm inventory."""
from .esa_material_plan import reconstruct_snapshot,combine_average
from .esa_public_cohort import TASKS,pin
from .esa_assimilation_cohort import ARMS
from .esa_rounding import digest

def verify_plan(plan,arrays,records):
    return _verify_plan(plan,arrays,records,"esa1b.frozen-material-plan.v1")

def _verify_plan(plan,arrays,records,schema):
    if set(plan)!={"payload","sha256"} or pin(plan["payload"])!=plan["sha256"]:
        raise ValueError("plan digest mismatch")
    p=plan["payload"]
    if (p.get("schema")!=schema or p.get("source_records")!=records
        or set(records)!=set(TASKS) or not all(r.get("qualified") is True for r in records.values())
        or p.get("held_answer_used_for_representation") is not False
        or p.get("semantic_evidence") is not False or p.get("admission") is not False
        or p.get("fixed_average_scale")!=.5):
        raise ValueError("unqualified or incompatible plan")
    expected={f"independent__{t}_{k}" for t in TASKS for k in ("left","right")}
    expected|={label+"__"+k for label in ("forward","reverse") for k in ("u","v",*("c_"+t for t in TASKS))}
    if set(arrays)!=expected or {k:digest(x) for k,x in sorted(arrays.items())}!=p.get("array_identity"):
        raise ValueError("frozen plan array identity mismatch")
    for t in TASKS:
        if {k:digest(arrays[f"independent__{t}_{k}"]) for k in ("left","right")}!=records[t]["factor_identity"]:
            raise ValueError("independent snapshot differs from original factors")
    return p

def arm_factors(arm,arrays):
    if arm not in ARMS:raise ValueError("unknown predeclared arm")
    if arm=="parent":return None
    def independent(t):
        return tuple(arrays[f"independent__{t}_{k}"].copy() for k in ("left","right"))
    if arm.startswith("independent-"):return independent(arm.split("-")[1])
    if arm=="arithmetic-average":return combine_average(*(independent(t) for t in TASKS))
    _,label,task=arm.split("-")
    snap={k.split("__")[1]:v for k,v in arrays.items() if k.startswith(label+"__")}
    if task=="average":return combine_average(*(reconstruct_snapshot(snap,t) for t in TASKS))
    return reconstruct_snapshot(snap,task)
