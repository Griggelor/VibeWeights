"""Research-only frozen factor snapshots and prospective two-source comparison.
No held answers or native model access in numerical plan construction.
"""
import numpy as np
from .esa_factor import FactorStream, relative_factor_error
from .esa_rounding import digest
from .esa_public_cohort import TASKS, PARENT, manifest, pin


def _pair(f):
    if type(f) is not dict or set(f)!={"left","right"}:
        raise ValueError("exact factor keys required")
    a,b=(np.asarray(f[k]) for k in ("left","right"))
    if a.dtype!=np.float32 or b.dtype!=np.float32 or a.ndim!=2 or b.ndim!=2:
        raise ValueError("expected FP32 factor matrices")
    if a.shape[1]!=4 or b.shape[1]!=4 or min(a.shape[0],b.shape[0])<4:
        raise ValueError("expected rank-four material")
    if not np.isfinite(a).all() or not np.isfinite(b).all():
        raise ValueError("nonfinite factor")
    return a.copy(),b.copy()


def _identity(x):
    return {k:digest(v) for k,v in sorted(x.items())}


def _bytes(x):
    return sum(v.nbytes for v in x.values())


def _snapshot(tracker, order):
    u,v=tracker.bases
    arrays={"u":u.astype(np.float32),"v":v.astype(np.float32)}
    for index,task in enumerate(order):
        arrays["c_"+task]=tracker.states[index].astype(np.float32)
    return arrays


def reconstruct_snapshot(snapshot,task):
    if task not in TASKS or set(snapshot)!={"u","v",*("c_"+t for t in TASKS)}:
        raise ValueError("invalid frozen snapshot")
    u,v,c=snapshot["u"],snapshot["v"],snapshot["c_"+task]
    if any(x.dtype!=np.float32 or x.ndim!=2 or not np.isfinite(x).all() for x in snapshot.values()):
        raise ValueError("invalid snapshot tensor")
    if u.shape[1]!=4 or v.shape[1]!=4 or c.shape!=(4,4):
        raise ValueError("invalid snapshot shape")
    return (u@c).astype(np.float32),v.copy()


def combine_average(a,b):
    # Fixed equal-weight task-arithmetic reference; no held-based scale tuning.
    if a[0].shape!=b[0].shape or a[1].shape!=b[1].shape:
        raise ValueError("incompatible material")
    return (np.concatenate((a[0]*np.float32(.5),b[0]*np.float32(.5)),axis=1),
            np.concatenate((a[1],b[1]),axis=1))


def build_plan(records,factors):
    """Original ESA1a manifest contract; unchanged public entry point."""
    return _build_plan(records,factors,manifest,"esa1b.frozen-material-plan.v1")


def _build_plan(records,factors,manifest_for,schema):
    """Internal numerical planner; callers must bind one exact cohort."""
    if set(records)!=set(TASKS) or set(factors)!=set(TASKS):
        raise ValueError("two exact source tasks required")
    parents=set()
    original={}
    for task in TASKS:
        rec=records[task]
        if (rec.get("task")!=task or rec.get("qualified") is not True
                or rec.get("parent_sha256")!=PARENT or rec.get("grant_sha256")!=manifest_for(task)["sha256"]):
            raise ValueError("source is not qualified/authorized")
        parents.add(rec.get("parent_material_sha256"))
        for k in ("zip_sha256","report_sha256","parent_material_sha256"):
            value=rec.get(k)
            if type(value) is not str or len(value)!=64 or any(c not in "0123456789abcdef" for c in value):
                raise ValueError("unpinned source identity")
        a,b=_pair(factors[task]);original[task]=(a,b)
        if rec.get("factor_identity")!=_identity({"left":a,"right":b}):
            raise ValueError("source factor identity mismatch")
    if len(parents)!=1 or len({(a.shape,b.shape) for a,b in original.values()})!=1:
        raise ValueError("different parent material or shape")
    shape=(original[TASKS[0]][0].shape[0],original[TASKS[0]][1].shape[0])
    independent={t+"_"+k:x for t,(a,b) in original.items() for k,x in (("left",a),("right",b))}
    arrays={"independent__"+k:x for k,x in independent.items()}
    ceiling=_bytes(independent)
    reference=combine_average(*(original[t] for t in TASKS))
    rows=[]
    for label,order in (("forward",TASKS),("reverse",tuple(reversed(TASKS)))):
        stream=FactorStream(4,4)
        for t in order: stream.add(*original[t])
        snapshot=_snapshot(stream,order)
        if _bytes(snapshot)>ceiling:raise ValueError("frozen shared snapshot exceeds independent byte ceiling")
        for k,x in snapshot.items():arrays[label+"__"+k]=x
        reconstructed={t:reconstruct_snapshot(snapshot,t) for t in TASKS}
        mixed=combine_average(*(reconstructed[t] for t in TASKS))
        errors={t:relative_factor_error(original[t],reconstructed[t]) for t in TASKS}
        rows.append(dict(order=list(order),label=label,snapshot_bytes=_bytes(snapshot),
                         snapshot_identity=_identity(snapshot),streaming_working_state_bytes=stream.state_bytes(),
                         task_relative_errors=errors,mean_recombined_relative_error=relative_factor_error(reference,mixed)))
    report=dict(schema=schema,shape=list(shape),rank=4,
                source_records=records,independent_snapshot_bytes=ceiling,common_frozen_byte_ceiling=ceiling,
                independent_snapshot_identity=_identity(independent),rows=rows,
                combined_all_arm_evidence_bytes=_bytes(arrays),
                array_identity=_identity(arrays),held_answer_used_for_representation=False,
                source_gate_used_only_for_eligibility=True,semantic_evidence=False,admission=False,
                fixed_average_scale=.5,original_archive_cost_excluded_from_comparison=True)
    return dict(payload=report,sha256=pin(report)),arrays
