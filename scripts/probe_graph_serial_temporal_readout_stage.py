"""Stage new independent candidates from actual frozen graph material.

Only the original dev221 teacher rows reach fitting and candidate selection.
The diagnostic traces are verified as provenance, never training data.
"""
from pathlib import Path
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.graph_full_reproduction import architecture
from vibeweights.serial_variation_acquisition import _pin
from vibeweights.serial_temporal_readout import stage,SEEDS,MODES
from vibeweights.serial_shortest_ingress import pinned_teacher_payloads
from vibeweights.social_serial_context import ContextGraphPeer
from probe_graph_serial_frozen_shortest_baseline import diagnose
from probe_graph_serial_shortest_ingress import restore_readback
from probe_graph_serial_six_continuation import main
from probe_graph_serial_persistent_revision import load
from probe_graph_serial_selection_readback import require

CONTRACT="actual-temporal-readout-staging-v1"

def acquire(a,prior,view,peers,data,grant):
    root=Path(__file__).resolve().parents[1]/"evidence"
    manifest=load(root,"dev227-measurement-inputs.json")
    proof=load(a.actual_temporal,"report.json");traces=load(a.actual_temporal,"traces.json")
    require(proof==load(root,"v08-dev226-temporal-latent-actual.json")
            and proof["measurement_pass"] and proof["source_unchanged"] and proof["cold_released"]
            and proof["baseline_grant_sha256"]==_hash(grant)
            and proof["traces_sha256"]==_hash(traces)==manifest["traces_sha256"]
            and proof["revision_sha256"]==view.pin and proof["checkpoint_sha256"]==grant["prior_checkpoint_sha256"],
            "temporal stage exact actual representation and lineage")
    require(manifest["source_owner"]=="g" and set(traces)==set(proof["graph_materials"])
            and all(_hash(rec)==proof["graph_materials"][o]["trace_sha256"] for o,rec in traces.items())
            and all(v["recurrence_tensor_sha256"]==manifest["recurrence_sha256"]
                    and v["pairs"]["temporal_distinction_lost_at_final"]==48 for v in proof["graph_materials"].values()),
            "temporal stage shared recurrence not independent replications")
    p=peers["g"]
    require(type(p) is ContextGraphPeer and p.artifact_sha256==manifest["source_sha256"]
            ==proof["graph_materials"]["g"]["artifact_sha256"],"temporal stage fixed source")
    p.ready();kind=p.core.kind;full=p.core._kernel.t;shapes,_=architecture(kind)
    tensors={k:full[k] for k in shapes};pin=_pin(full)
    require(_pin(tensors)==manifest["recurrence_sha256"]==pin,"temporal stage exact original recurrence")
    require(traces["g"]["inputs_sha256"]==_hash([r["payload"][1:] for r in data]),
            "temporal stage exact diagnostic provenance")
    del traces
    teacher=load(a.shortest_cohort,"teacher.json")
    pinned_teacher_payloads(teacher)
    require(_hash(teacher)==manifest["teacher_sha256"],"temporal stage exact original teacher")
    authority=_hash(["dev227-explicit-teacher-only-acquisition",manifest,view.pin])
    seal=stage(tensors,kind,teacher,a.output/"candidates",source_pin=p.artifact_sha256,
               teacher_pin=manifest["teacher_sha256"],authority_pin=authority)
    require(_pin(full)==pin and len(seal["candidates"])==len(SEEDS)*len(MODES),"temporal stage complete frozen source")
    p.ready()
    _write(a.output/"seal.json",seal)
    result={"contract":CONTRACT,"status":"COMPLETED","staging_pass":True,
            "seal_sha256":_hash(seal),"source_owner":"g","source_sha256":p.artifact_sha256,
            "recurrence_sha256":pin,"teacher_sha256":manifest["teacher_sha256"],
            "held_sha256":manifest["held_sha256"],"selected":seal["selected"],
            "candidate_count":len(seal["candidates"]),"teacher_cases":48,
            "held_used":False,"diagnostic_used_for_fit":False,"actual_population_episodes":0,
            "admission_authorized":False,"new_skill_claimed":False}
    return result,{"teacher_trace_sha256":seal["teacher_trace_sha256"],"actual_diagnostic_trace_sha256":proof["traces_sha256"]}

if __name__=="__main__":
    main(readback=lambda a,p,d:restore_readback(a,p,d,
         after=lambda a,p,c,t,r:diagnose(a,p,c,t,r,after=acquire)))
