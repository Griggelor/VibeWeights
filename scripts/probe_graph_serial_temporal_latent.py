"""Actual frozen temporal latent readback; no new native population episode."""
from collections import defaultdict
from pathlib import Path
import torch
from vibeweights.qwen3_fragments import _hash
from vibeweights.graph_full_reproduction import architecture
from vibeweights.reachability_weights import N,STEPS,encode_input
from vibeweights.serial_variation_acquisition import _pin
from vibeweights.serial_graph_latent_trace import trace
from vibeweights.serial_frozen_shortest_baseline import classify,pair_discrimination
from vibeweights.social_serial_context import ContextGraphPeer,ContextWspPeer
from vibeweights.serial_assimilation import AcquiredReadoutPeer
from vibeweights.serial_second_peer import SecondSkillPeer
from probe_graph_serial_frozen_shortest_baseline import diagnose
from probe_graph_serial_six_continuation import main
from probe_graph_serial_shortest_ingress import restore_readback
from probe_graph_serial_persistent_revision import load
from probe_graph_serial_selection_readback import require

CONTRACT="actual-frozen-graph-temporal-latent-probe-v1"

@torch.inference_mode()
def measure(a,prior,view,peers,data,grant):
    root=Path(__file__).resolve().parents[1]/"evidence"
    report=load(a.actual_baseline,"report.json")
    manifest=load(root,"dev226-measurement-inputs.json")
    require(report==load(root,"v08-dev225-frozen-interface-actual.json") and report["measurement_pass"]
            and len(report["gates"])==12 and all(report["gates"].values())
            and report["grant"]==grant and report["grant_sha256"]==_hash(grant)==manifest["grant_sha256"]
            and report["new"]["outcome"]=="NO_EXPOSED_INTERFACE","temporal actual dev225 interface limitation")
    records=load(a.actual_baseline,"records.json")
    require(_hash(records)==report["records_sha256"]==manifest["records_sha256"],"temporal actual baseline records")
    new=classify(records["new"]);new["paired_discrimination"]=pair_discrimination(data,records["new"])
    require(new==report["new"] and classify(records["old_controls"])==report["old_controls"]
            and new["native_forwards"]==0 and report["old_controls"]["native_forwards"]>0,
            "temporal independently recomputed baseline")
    require(all(r["payload_sha256"]==_hash(c["payload"]) for r,c in zip(records["new"],data)),
            "temporal exact diagnostic input coverage")
    del records
    raw=[r["payload"][1:] for r in data];b=len(raw)
    require(b==104,"temporal exact diagnostic cohort")
    x=torch.stack([encode_input(p) for p in raw])
    pairs=defaultdict(list)
    for i,r in enumerate(data):
        if r["pair_id"] is not None:pairs[r["pair_id"]].append(i)
    require(len(pairs)==48 and all(len(p)==2 for p in pairs.values()),"temporal exact pairs")
    traces={};summary={};ignored=[]
    for owner,p in sorted(peers.items()):
        p.ready()
        if type(p) is ContextGraphPeer:
            kind=p.core.kind;full=p.core._kernel.t
            get_final=lambda:p.core._kernel.forward(x,return_state=True)
            final_calls=1
        elif type(p) is AcquiredReadoutPeer:
            kind=p.child.m["architecture"];full=p.child.t
            get_final=lambda:torch.cat([p.child.state(q) for q in raw],dim=0)
            final_calls=b
        elif type(p) is SecondSkillPeer:
            kind=p.child.m["architecture"];full=p.child.t
            get_final=lambda:torch.tensor(p.child.evaluate_raw(raw)["states"],dtype=torch.float32)
            final_calls=1
        else:
            require(type(p) is ContextWspPeer,"temporal exact non-graph receiver type")
            ignored.append(owner);continue
        pin=_pin(full);shapes,_=architecture(kind);t={k:full[k] for k in shapes}
        rec=trace(t,kind,raw,expected_tensors_sha256=_pin(t),horizons=list(range(1,STEPS+1)),
                  forward_limit=STEPS,state_byte_limit=4*b*N*(STEPS+2))
        states=torch.tensor(rec["states"],dtype=torch.float32);query=torch.tensor(rec["query"],dtype=torch.float32)
        final=get_final()
        require(final.shape==(b,N) and torch.equal(states[:,-1],final) and _pin(full)==pin,
                "temporal exact normal final state and full owner tensors")
        p.ready()
        # Generic external coordinate observation, not an inference readout.
        # Compare temporal values selected by the literal input query.
        projection=(states*query.unsqueeze(1)).sum(dim=-1)
        measures={"pairs":len(pairs),"same_full_temporal_state":0,"different_query_projection":0,
                  "same_final_query_projection":0,"temporal_distinction_lost_at_final":0}
        for i,j in pairs.values():
            diff=not torch.equal(projection[i],projection[j])
            same_final=bool(projection[i,-1]==projection[j,-1])
            measures["same_full_temporal_state"]+=int(torch.equal(states[i],states[j]))
            measures["different_query_projection"]+=int(diff)
            measures["same_final_query_projection"]+=int(same_final)
            measures["temporal_distinction_lost_at_final"]+=int(diff and same_final)
        traces[owner]=rec
        summary[owner]={"artifact_sha256":p.artifact_sha256,"full_tensor_sha256":pin,
                        "recurrence_tensor_sha256":rec["tensor_sha256"],"trace_sha256":_hash(rec),
                        "final_state_exact":b,"native_trace_batch_forwards":rec["native_batch_forwards"],
                        "native_final_check_batch_forwards":final_calls,
                        "logical_recurrent_case_steps":rec["logical_recurrent_case_steps"]+b*STEPS,
                        "exported_float32_bytes":rec["exported_float32_bytes"],"pairs":measures}
    require(len(traces)==3 and len(ignored)==3,"temporal exact three graph material interfaces")
    result={"contract":CONTRACT,"status":"COMPLETED","measurement_pass":True,
            "baseline_grant_sha256":report["grant_sha256"],"baseline_records_sha256":report["records_sha256"],
            "revision_sha256":view.pin,"checkpoint_sha256":grant["prior_checkpoint_sha256"],
            "diagnostic_cohort_sha256":grant["cohort_sha256"],"cases":b,"graph_materials":summary,
            "non_graph_receivers":ignored,"traces_sha256":_hash(traces),"native_trace_batch_forwards":sum(v["native_trace_batch_forwards"] for v in summary.values()),
            "native_final_check_batch_forwards":sum(v["native_final_check_batch_forwards"] for v in summary.values()),
            "logical_recurrent_case_steps":sum(v["logical_recurrent_case_steps"] for v in summary.values()),
            "exported_float32_bytes":sum(v["exported_float32_bytes"] for v in summary.values()),
            "actual_population_episodes":0,"training_authorized":False,"admission_authorized":False,
            "new_skill_claimed":False,"intrinsic_weight_deficit_established":False}
    return result,traces

if __name__=="__main__":
    main(readback=lambda a,p,d:restore_readback(a,p,d,
         after=lambda a,p,c,t,r:diagnose(a,p,c,t,r,after=measure)))
