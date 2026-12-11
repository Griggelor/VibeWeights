"""Actual frozen native operation expert with controlled memory withholding.

Typed payload delivery is deliberately fixed by the experimental adapter.
No learned retrieval, routing or general causal credit. No new training.
"""
import argparse,json,random
from pathlib import Path
import torch
from safetensors.torch import load_file
from probe_cold_operation_qualification import direct_prefix,NativeOperation,dump
from probe_cold_prefix_confirmation import load_fit
from probe_native_fragment_coalition import QWEN,HEAD,operation_payload
from probe_heterogeneous_social_experience import SMOL24,SMOL_HEAD
from probe_cross_family_prefix_bridge import digest
from probe_real_language_baselines import sha_file,state_hash
from vibeweights.environment import Environment,Signal,Limits
from vibeweights.context import Action,Op
from vibeweights.knowledge import KnowledgeLedger,Access

PINS={"qwen":(QWEN,HEAD),"smol":(SMOL24,SMOL_HEAD)}
# Each independent group contains positive, negative and unspecified operation.
# Targets are used only by the independent verifier and report.
GROUPS=(
 ("Keep the existing curvature unchanged.","Change the curvature to its inverse direction.","No decision has been made about the curvature."),
 ("The polarity of the current trace must remain as it is.","The polarity of the current trace must become its opposite.","The current trace has a polarity, but its transformation is unspecified."),
 ("Retain the initial direction of the pointer.","Replace the initial direction of the pointer with the opposite one.","Either pointer direction is permitted; neither has been selected."),
 ("The proposed flip of the winding was cancelled; keep the winding.","The proposed retention of the winding was cancelled; flip the winding.","A flip and a retention of the winding are under consideration."),
 ("For the displacement, leave the original sign intact.","For the displacement, take the negative of the original sign.","The displacement is recorded without an instruction to change it."),
 ("Do not alter the orientation of the dial.","Reverse the orientation of the dial.","The choice of whether to reverse the dial is postponed."),
 ("Maintain the present direction of the rotor rather than reversing it.","Reverse the rotor rather than maintaining its present direction.","The rotor may keep or reverse its direction; there is no requirement."),
 ("Preserve the polarity of the pulse; disregard the suggested reversal.","Invert the polarity of the pulse; disregard the suggested preservation.","Both keeping and inverting the pulse polarity are proposed, with no choice yet."))
LABELS=(1,-1,0)
FALLBACK="No transformation has been authorized."
DISTRACTOR="The apparatus is made of metal."
ARMS=("full","repeat","without_payload","without_distractor","substitution")
COHORT=digest([GROUPS,LABELS,FALLBACK,DISTRACTOR,ARMS])
OWNER=Access("native-memory-operation")
TOPIC="memory:operation-token-payload"
GOAL=("global","operation:answer")
INPUT=(Signal("global","request:operation",(1,)),)

class MemoryOperation(NativeOperation):
    id=OWNER.expert
    def __init__(self,prefix,head,*,ids,fallback):
        super().__init__(prefix,head);self.ids=tuple(ids);self.fallback=fallback
        self.payload=None
    def relevant(self,snapshot):
        return INPUT[0] in snapshot and not any(s.topic==GOAL[1] for s in snapshot)
    def memory_action(self,snapshot,view):
        loaded={r.id for r in view.records}
        for rid in self.ids:
            if rid not in loaded:return Action(Op.READ,record=rid)
        return None
    def forward_with_memory(self,snapshot,view):
        records=[r for r in view.records if r.topic==TOPIC]
        if len(records)>1:raise RuntimeError("ambiguous payload")
        self.payload=records[0].values if records else self.fallback
        # The real native callback receives only the typed token payload.
        # Neither the oracle label nor the experimental arm is passed to it.
        return super().forward((Signal("global","operation:tokens",self.payload),))

def arm(ledger,prefix,head,ids,fallback,expected):
    e=MemoryOperation(prefix,head,ids=ids,fallback=fallback)
    result=Environment([e],{GOAL:lambda _,v:v==(expected,)}).run(
        INPUT,GOAL,knowledge=ledger,access={e.id:OWNER},
        limits=Limits(steps=3,rounds=8,signals=8),_trace_memory_forward_views=True)
    raw=[h["values"][0] for h in result["hypotheses"] if h["topic"]==GOAL[1]]
    reads=[t[2] for t in result["memory_trace"] if t[1]==int(Op.READ)]
    if result["faults"] or e.calls!=1 or len(raw)!=1 or reads!=list(ids) or len(result["memory_forward_views"])!=1:
        raise RuntimeError("actual invocation or read mismatch")
    if set(result["memory_forward_views"][0]["records"])!=set(ids):
        raise RuntimeError("actual invocation view mismatch")
    if (result["status"]=="OK")!=(raw[0]==expected) or result["status"] not in ("OK","STAGNATION"):
        raise RuntimeError("independent oracle mismatch")
    return {"prediction":raw[0],"scores":e.scores,"payload":e.payload,"native_calls":e.calls,
            "read_ids":ids,"environment":result}

def main():
    a=argparse.ArgumentParser();a.add_argument("--model",choices=PINS,required=True)
    a.add_argument("--head",type=Path,required=True);a.add_argument("--output",type=Path,required=True);p=a.parse_args()
    p.output.mkdir(parents=True,exist_ok=False)
    report={"contract":"dev290-native-memory-withholding-v1","model":p.model,"cohort":COHORT,
            "promotion":False,"full_dl1_pass":False,"causal_experience_admitted":False}
    try:
        torch.set_num_threads(2);torch.manual_seed(290)
        pin,head_pin=PINS[p.model]
        if sha_file(p.head)!=head_pin:raise RuntimeError("head pin mismatch")
        prefix,tok=direct_prefix(p.model,pin);head=load_fit(load_file(str(p.head)),"operation")
        fallback=operation_payload(tok,FALLBACK);rows=[]
        if len({s for g in GROUPS for s in g})!=24:raise RuntimeError("duplicate cohort")
        with KnowledgeLedger(p.output/"knowledge.sqlite") as l:
            distractor=l.store(OWNER,scope="global",key="distractor",topic="memory:unrelated-token-payload",
                values=operation_payload(tok,DISTRACTOR),source="constructed-fixture",status="VERIFIED").id
            # VERIFIED here means the recorded token payload is exact, not
            # that a natural-language claim is empirically true.
            material=[]
            for g,group in enumerate(GROUPS):
                material.append([l.store(OWNER,scope="global",key=f"g{g}:{i}",topic=TOPIC,
                    values=operation_payload(tok,text),source="constructed-fixture",status="VERIFIED").id
                    for i,text in enumerate(group)])
            l.db.execute("BEGIN")
            try:
                for g,group in enumerate(GROUPS):
                    for i,text in enumerate(group):
                        target=LABELS[i];alt=(i+1)%3;primary=material[g][i];other=material[g][alt]
                        spec={"full":(primary,distractor),"repeat":(primary,distractor),
                              "without_payload":(distractor,),"without_distractor":(primary,),
                              "substitution":(other,distractor)}
                        order=list(ARMS);random.Random(290+g*3+i).shuffle(order)
                        results={name:arm(l,prefix,head,spec[name],fallback,target) for name in order}
                        for name,aresult in results.items():
                            wanted=fallback if name=="without_payload" else l.current_verified(other if name=="substitution" else primary,OWNER).values
                            if tuple(aresult["payload"])!=wanted:raise RuntimeError("payload binding")
                        rows.append({"group":g,"text":text,"target":target,"alternative_text":group[alt],
                                     "alternative_target":LABELS[alt],"primary":primary,"alternative":other,
                                     "distractor":distractor,"order":order,"arms":results})
            finally:l.db.rollback()
            if l.db.execute("PRAGMA quick_check").fetchone()!=("ok",):raise RuntimeError("ledger integrity")
            if l.db.execute("SELECT COUNT(*) FROM knowledge_experience_v1").fetchone()!=(0,):raise RuntimeError("unexpected credit")
        counts={name:sum(row["arms"][name]["prediction"]==row["target"] for row in rows) for name in ARMS}
        invariance={name:sum(row["arms"][name]["scores"]==row["arms"]["full"]["scores"] for row in rows)
                    for name in ("repeat","without_distractor")}
        substitution=sum(row["arms"]["substitution"]["prediction"]==row["alternative_target"] for row in rows)
        positive_omission=sum(row["arms"]["without_payload"]["prediction"]==row["target"] for row in rows if row["target"]!=0)
        unknown_omission=sum(row["arms"]["without_payload"]["prediction"]==0 for row in rows if row["target"]==0)
        unchanged=state_hash(prefix)==pin and sha_file(p.head)==head_pin
        calls=sum(v["native_calls"] for row in rows for v in row["arms"].values())
        gate=unchanged and counts["full"]>=22 and invariance=={"repeat":24,"without_distractor":24} and substitution>=22 and positive_omission<=2 and unknown_omission==8 and calls==120
        report.update(status="COMPLETED",rows=rows,counts=counts,score_invariance=invariance,
                      alternative_correct=substitution,positive_omission_correct=positive_omission,
                      unknown_omission_correct=unknown_omission,source_and_head_unchanged=unchanged,
                      prefix_sha256=pin,head_sha256=head_pin,native_calls=calls,fallback_payload=fallback,
                      ledger_sha256=sha_file(p.output/"knowledge.sqlite"),bounded_gate=gate,
                      full_model_loaded=False)
    except Exception as exc:
        report.update(status="FAILED",error=type(exc).__name__+": "+str(exc));raise
    finally:dump(p.output/"report.json",report)
if __name__=="__main__":main()
