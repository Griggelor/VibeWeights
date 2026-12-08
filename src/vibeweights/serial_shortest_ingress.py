"""Read-only ingress proposal from an actual evolved six-owner checkpoint.

The proposed transport symbol conveys no task or owner semantics. No
teacher labels, held cases, native allocation, learning or revision authority
enter the perception proposal. The actual predecessor must be restored by
the existing SixContinuation verifier before calling this boundary.
"""
from .qwen3_fragments import _hash,_hex
from .managed_serial_application import _idle
from .serial_persistent_ingress import inspect_ingress
from .serial_persistent_runtime import _head_pin
from .serial_six_runtime import baseline_guard
from .serial_six_continuation import SixContinuation
from .serial_shortest_skill import TAG
from .social_serial import require

CONTRACT="serial-shortest-ingress-proposal-v1"
TEACHER_SHA256="b5236940417b864d4927f161a54739567d91ce1f535bda90ea814584db92fafb"
COHORT_SHA256="4923278a626ee03f5ab4659fbce87b178d72c72a68119daee7b05618be403c79"
GATES=frozenset(("actual_evolved_bases","explicit_wrong_checkpoint_refused",
    "actual_atomic_rollback","stale_refused","wrong_recovery_intent_refused",
    "one_step_recovered","multi_step_recovery_refused","actual_complete_eight",
    "all_actual_step_coverage","exact_old_four","held_frozen",
    "all_repeated_diagnostics","prior_store_unchanged","same_session_history",
    "atomic_nine_checkpoints","cold_final"))

def pinned_teacher_payloads(rows):
    """External cohort boundary, not a native input transform."""
    require(type(rows) is list and len(rows)==48 and _hash(rows)==TEACHER_SHA256,
            "shortest ingress exact actual teacher cohort")
    return [list(r["payload"]) for r in rows]

def inspect_shortest_ingress(registry,heads,payloads,*,expected_inputs_sha256,seed=222101):
    """Pure transport compatibility only; receives inputs, not answers."""
    _hex(expected_inputs_sha256)
    require(type(payloads) is list and len(payloads)==48 and
            all(type(p) is list and p and type(p[0]) is int and p[0]==TAG for p in payloads)
            and _hash(payloads)==expected_inputs_sha256,
            "shortest ingress exact input pin and proposed symbol")
    require(type(registry) is dict and str(TAG) not in registry,
            "shortest ingress symbol must be unused")
    require(type(heads) is dict and len(heads)==36,
            "shortest ingress exact six-owner head count")
    result=inspect_ingress(registry,heads,payloads,seed=seed,max_new_symbols=1)
    require(result["known_observations"]==0 and len(result["contexts"])==1
            and result["contexts"][0]["context"]==TAG
            and result["contexts"][0]["distinct_payloads"]==48
            and result["contexts"][0]["distinct_compatible_structures"]==24
            and result["contexts"][0]["opaque_observations"]==0,
            "shortest ingress exact distinct teacher graph inputs")
    require(len(result["proposals"])<=1,"shortest ingress single proposal")
    if result["proposals"]:
        proposal=result["proposals"][0];slot=proposal["slot"]
        require(proposal["context"]==TAG and slot not in registry.values()
                and all(v[0][slot]==0. for v in heads.values())
                and result["proposed_registry"]=={**registry,str(TAG):slot},
                "shortest ingress exact neutral additional slot")
    else:
        require(result["proposed_registry"]==registry,"shortest ingress no silent registry change")
    return {"contract":CONTRACT,"inputs_sha256":expected_inputs_sha256,
            "outcome":"PROPOSED_ONLY" if result["proposals"] else "NO_NEUTRAL_SLOT",
            **result,"native_execution_authorized":False,"perception_revision_authorized":False,
            "competence_deficit_established":False,"new_skill_claimed":False}

def checked_continuation(report,expected_report_sha256):
    _hex(expected_report_sha256)
    require(type(report) is dict and _hash(report)==expected_report_sha256
            and report.get("contract")=="six-reusable-continuation-probe-v1"
            and report.get("status")=="COMPLETED" and report.get("continuation_pass") is True
            and report.get("actual_native_episodes")==16 and report.get("aborted_native_attempts")==2
            and report.get("all_prior_stores_unchanged") is True and report.get("diagnostic_only") is True
            and report.get("admission_authorized") is False and report.get("new_skill_claimed") is False,
            "shortest ingress actual positive continuation report")
    segments=report.get("segments")
    require(type(segments) is list and len(segments)==2 and
            all(type(s) is dict for s in segments),"shortest ingress exact two measured segments")
    require([s.get("ordinal") for s in segments]==[2,3] and all(
            s.get("actual_native_episodes")==8 and type(s.get("gates")) is dict
            and set(s["gates"])==GATES and all(v is True for v in s["gates"].values())
            and type(s.get("actual_head_updates")) is int and s["actual_head_updates"]>=2
            for s in segments),"shortest ingress exact continuation gates")
    a,b=segments
    require(b["prior_checkpoint_sha256"]==a["checkpoints"]["final"]
            and b["prior_heads_sha256"]==a["final_heads_sha256"]
            and a["prior_checkpoint_sha256"]==report["prior_checkpoint_sha256"]
            and a["prior_heads_sha256"]==report["initial_heads_sha256"],
            "shortest ingress exact continuation ancestry")
    return a,b

def plan_shortest_ingress(prior,report,teacher_rows,*,expected_report_sha256,expected_checkpoint_sha256):
    """The actual restored predecessor, not a naked registry or report, owns state."""
    _hex(expected_checkpoint_sha256)
    a,b=checked_continuation(report,expected_report_sha256)
    require(type(prior) is SixContinuation and type(prior.prior) is SixContinuation
            and prior.grant["ordinal"]==3 and prior.prior.grant["ordinal"]==2
            and prior.count==prior.prior.count==8 and prior.pop is None and prior.peer is None
            and prior.prior.pop is None and prior.prior.peer is None
            and prior.resources()["resident_bytes"]==0,
            "shortest ingress exact exhausted cold evolved application")
    _idle(prior.live)
    require(prior.checkpoint()==expected_checkpoint_sha256==b["checkpoints"]["final"]
            and prior.prior.checkpoint()==a["checkpoints"]["final"]
            and prior.pin==b["grant_sha256"] and prior.prior.pin==a["grant_sha256"]
            and _head_pin(prior.current_heads)==b["final_heads_sha256"]
            and _head_pin(prior.prior.current_heads)==a["final_heads_sha256"]
            and prior.steps==b["actual_head_updates"] and prior.prior.steps==a["actual_head_updates"],
            "shortest ingress exact actual evolved checkpoint and heads")
    before=baseline_guard(prior.live.db,extension_schema={})
    payloads=pinned_teacher_payloads(teacher_rows)
    result=inspect_shortest_ingress(prior.grant["registry"],prior.current_heads,payloads,
                                    expected_inputs_sha256=_hash(payloads))
    require(prior.checkpoint()==expected_checkpoint_sha256
            and baseline_guard(prior.live.db,extension_schema={})==before
            and prior.resources()["resident_bytes"]==0,
            "shortest ingress source unchanged")
    return {**result,"session":prior.session,"checkpoint_sha256":expected_checkpoint_sha256,
            "continuation_report_sha256":expected_report_sha256,"cohort_sha256":COHORT_SHA256,
            "teacher_sha256":TEACHER_SHA256,"population_sha256":prior.grant["population_sha256"],
            "source_guard":before,"source_unchanged":True}
