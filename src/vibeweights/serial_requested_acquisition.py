"""Execute an explicitly approved local learning bid on independently staged material.

A bid is not permission. Revalidate it against current actual experience,
bind the historical qualified variation to the same parent and prefix, and
approve a separate bounded experiment. No live weights or topology change.
"""
import json
import shutil
import tempfile
from pathlib import Path
from .abi import ContractError
from .qwen3_fragments import _hash,_hex,_write
from .serial_learning_requests import plan_learning_requests,OPERATOR,TEACHER_CASES,HELD_CASES
from .serial_local_variation import _context,plan_variation
from .serial_reactivation_readback import _episodes
from .serial_variation_acquisition import stage_acquisition,AcquiredVariation,TAG,SEEDS,MODES
from .reachability_protocol import decode,structural_signature
from .managed_serial_application import _weight_cap
from .social_serial import require

CONTRACT="serial-requested-acquisition-experiment-v1"
POLICY="serial-requested-acquisition-host-grant-v1"
SOURCES=("clone","mutation")
CONTROLS=("initial","shuffled","trained")


def _grant(grant,pin,bid,plan,teacher_sha256,held_sha256,seed):
    _hex(pin);_hex(teacher_sha256);_hex(held_sha256)
    require(type(grant) is dict and _hash(grant)==pin and set(grant)=={
        "contract","learning_plan_sha256","bid_id","teacher_sha256","held_sha256","seed",
        "max_teacher_cases","max_held_cases","max_child_bytes","max_staged_bytes","controls","experimental_only"}
        and grant["contract"]==POLICY and grant["experimental_only"] is True
        and grant["learning_plan_sha256"]==_hash(plan) and grant["bid_id"]==bid["id"]
        and grant["teacher_sha256"]==teacher_sha256 and grant["held_sha256"]==held_sha256
        and grant["seed"]==seed and seed in SEEDS and grant["controls"]==list(CONTROLS),
        "requested acquisition explicit experiment grant")
    require(all(type(grant[k]) is int for k in ("max_teacher_cases","max_held_cases","max_child_bytes","max_staged_bytes"))
        and grant["max_teacher_cases"]==bid["requested_teacher_cases"]==TEACHER_CASES
        and grant["max_held_cases"]==bid["requested_held_cases"]==HELD_CASES
        and bid["required_child_bytes"]<=_weight_cap(grant["max_child_bytes"])
        and 6*bid["required_child_bytes"]<=_weight_cap(grant["max_staged_bytes"]),
        "requested acquisition grant capacity")


def validate_request(current,origin,opportunity,learning,variation,qualification,*,learning_sha256,
                     qualification_sha256,teacher,checker,grant,grant_sha256,teacher_rows,teacher_sha256,
                     held_sha256,excluded,seed):
    require(current is not origin and current.db is not origin.db,"requested acquisition distinct evidence stores")
    _hex(learning_sha256);_hex(qualification_sha256)
    require(_hash(learning)==learning_sha256 and _hash(qualification)==qualification_sha256,
        "requested acquisition evidence pins")
    require(len(learning["chosen"])==1,"requested acquisition one selected local bid")
    bid=next(b for b in learning["bids"] if b["id"]==learning["chosen"][0])
    require(bid["operator"]==OPERATOR and bid["context"]==TAG and not bid["learning_authorized"]
        and not bid["admission_authorized"],"requested acquisition supported local operator")
    _grant(grant,grant_sha256,bid,learning,teacher_sha256,held_sha256,seed)
    actual=plan_learning_requests(current,opportunity,opportunity_sha256=learning["opportunity_sha256"],
        teacher=teacher,checker=checker,teacher_id=bid["teacher_id"],checker_id=bid["checker_id"],
        teacher_sha256=bid["teacher_sha256"],checker_sha256=bid["checker_sha256"],seed=learning["seed"],
        max_requests=learning["max_requests"],max_teacher_cases=learning["max_teacher_cases"],
        max_child_weight_bytes=learning["max_child_weight_bytes"])
    require(actual==learning,"requested acquisition current bid readback")
    session=learning["session"];auth=learning["authorization_sha256"]
    chain,report,boundary,materials=_context(current,session,learning["checkpoint"],auth)
    old_chain,old_report,old_boundary,old_materials=_context(origin,session,variation["checkpoint"],auth)
    require(chain==old_chain and report==old_report and materials==old_materials
        and old_boundary["episodes"]<boundary["episodes"]
        and _episodes(current.db,session)[:old_boundary["episodes"]]==_episodes(origin.db,session),
        "requested acquisition historical qualified source prefix")
    actual_var=plan_variation(origin,session,variation["checkpoint"],authorization_sha256=auth,
        seed=variation["seed"],max_births=variation["max_births"])
    require(actual_var==variation and len(variation["chosen"])==1,"requested acquisition exact variation")
    req=next(r for r in variation["requests"] if r["id"]==variation["chosen"][0])
    require(req["parent"]==bid["parent"] and qualification["checkpoint"]==variation["checkpoint"]
        and qualification["plan_sha256"]==_hash(variation)
        and qualification["mutation_retains_all_families"] is True and qualification["clone_reproduced"] is True
        and qualification["admitted"] is False and qualification["new_competence_claim"] is False,
        "requested acquisition qualified same parent")
    require(type(teacher_rows) is list and len(teacher_rows)==TEACHER_CASES and _hash(teacher_rows)==teacher_sha256,
        "requested acquisition fresh teacher pin")
    seen=set(excluded)
    # Include every graph-shaped exposure, even unsupported numeric contexts.
    for raw, in current.db.execute("SELECT receipt FROM social_episodes_v1 WHERE session=?",(session,)):
        p=json.loads(raw)["payload"]
        try:n,e,_,_=decode(p[1:]);seen.add(structural_signature(n,e))
        except ContractError:continue
    for row in teacher_rows:
        require(type(row) is dict and set(row)=={"payload","expected"} and type(row["expected"]) is int
            and row["expected"] in (0,1),"requested acquisition teacher schema")
        sig=structural_signature(*decode(row["payload"])[:2])
        require(sig not in seen,"requested acquisition teacher exposure overlap");seen.add(sig)
        payload=(bid["context"],*row["payload"])
        require(teacher(payload)==row["expected"] and checker(payload,row["expected"]) is True,
            "requested acquisition fresh independent teaching")
    require(sum(r["expected"] for r in teacher_rows)==TEACHER_CASES//2,"requested acquisition balanced teaching")
    return bid,boundary,old_boundary


def execute_request(current,origin,opportunity,learning,variation,qualification,material_root,candidate_root,output,*,
                    learning_sha256,qualification_sha256,teacher,checker,grant,grant_sha256,teacher_rows,
                    teacher_sha256,held_sha256,excluded,seed,source_weight_cap):
    bid,boundary,old_boundary=validate_request(current,origin,opportunity,learning,variation,qualification,
        learning_sha256=learning_sha256,qualification_sha256=qualification_sha256,teacher=teacher,checker=checker,
        grant=grant,grant_sha256=grant_sha256,teacher_rows=teacher_rows,teacher_sha256=teacher_sha256,
        held_sha256=held_sha256,excluded=excluded,seed=seed)
    out=Path(output).absolute();require(not out.exists() and not out.is_symlink(),"requested acquisition output exists")
    out.parent.mkdir(parents=True,exist_ok=True)
    tmp=Path(tempfile.mkdtemp(prefix=".requested-acquisition-",dir=out.parent));results={}
    try:
        for source in SOURCES:
            for mode in CONTROLS:
                dst=tmp/source/mode
                pin=stage_acquisition(origin,variation,material_root,candidate_root,qualification["candidate_pins"][source],
                    source,teacher_rows,dst,teacher_sha256=teacher_sha256,excluded=excluded,seed=seed,mode=mode,
                    source_weight_cap=source_weight_cap,child_weight_cap=grant["max_child_bytes"])
                child=AcquiredVariation(dst,expected_sha256=pin,weight_budget_bytes=grant["max_child_bytes"])
                m=child.m
                results[source+"-"+mode]={"sha256":pin,"fit":m["fit"],"inherited_sha256":m["inherited_sha256"],
                    "weights_sha256":m["weights_sha256"],"bytes":m["weight_bytes"]}
                del child
        require(sum(x["bytes"] for x in results.values())<=grant["max_staged_bytes"],
            "requested acquisition staged payload cap")
        require(_context(current,learning["session"],learning["checkpoint"],learning["authorization_sha256"])[2]==boundary
            and _context(origin,variation["session"],variation["checkpoint"],variation["authorization_sha256"])[2]==old_boundary,
            "requested acquisition source changed")
        record={"contract":CONTRACT,"learning_plan_sha256":learning_sha256,"bid_id":bid["id"],
            "current_checkpoint":learning["checkpoint"],"variation_plan_sha256":_hash(variation),
            "qualification_sha256":qualification_sha256,"grant_sha256":grant_sha256,"teacher_sha256":teacher_sha256,
            "held_sha256":held_sha256,"context":bid["context"],"parent":bid["parent"]["id"],"results":results,
            "admitted":False}
        _write(tmp/"request-execution.json",record);require(not out.exists(),"requested acquisition output exists")
        tmp.rename(out);return record
    finally:
        if tmp.exists():shutil.rmtree(tmp)
