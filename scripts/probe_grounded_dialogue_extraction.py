"""Matched fresh teacher extraction comparison, not a DL1 or admission gate."""
import argparse
from dataclasses import replace
from pathlib import Path
import torch
from huggingface_hub import snapshot_download
from transformers import AutoTokenizer,AutoModelForCausalLM
from probe_behavioral_teacher_relevance import MODELS
from probe_bootstrap_family_comparison import model_hash
from probe_real_language_baselines import local_peer,sha_file
from probe_cross_family_prefix_bridge import digest
from probe_cold_operation_qualification import dump
from vibeweights.bootstrap import BootstrapExpert
from vibeweights.dialogue_grounding import PROFILE,ground
from vibeweights.dialogue_learning import extract_relation
from vibeweights.abi import ContractError

# Fresh cases; original labels never enter model prompts.
ROWS=[
 ("premise","The dispatch of item 54 must precede item 16.",[54,16]),
 ("premise","Batch 31 is released only after batch 58.",[58,31]),
 ("premise","Stage 49 cannot start until stage 12 finishes.",[12,49]),
 ("premise","The fitting of part 23 comes before part 62.",[23,62]),
 ("premise","Prüfung 57 erfolgt erst nach Prüfung 29.",[29,57]),
 ("premise","Aufgabe 41 muss vor Aufgabe 14 beendet sein.",[41,14]),
 ("premise","Vorgang 36 geht Vorgang 52 zeitlich voraus.",[36,52]),
 ("premise","Schritt 63 schließt sich an Schritt 25 an.",[25,63]),
 ("query","Does task 46 occur after task 18?",[18,46]),
 ("query","Is delivery 21 earlier than delivery 61?",[21,61]),
 ("query","Must assembly 53 be finished before assembly 7 begins?",[53,7]),
 ("query","Is test 38 scheduled to follow test 24?",[24,38]),
 ("query","Liegt Schritt 45 vor Schritt 17?",[45,17]),
 ("query","Folgt Station 33 zeitlich auf Station 56?",[56,33]),
 ("query","Findet Messung 60 erst nach Messung 26 statt?",[26,60]),
 ("query","Geht Freigabe 19 der Freigabe 47 voraus?",[19,47]),
 ("correction","Correction: part 64, not part 35, now follows part 22.",[22,64]),
 ("correction","Revised order: task 51 precedes task 13, replacing task 30 as its predecessor.",[51,13]),
 ("correction","Update: operation 27 must occur before operation 44 instead of operation 15.",[27,44]),
 ("correction","The previous plan is withdrawn; batch 39 now follows batch 11 instead of batch 50.",[11,39]),
 ("correction","Korrektur: Auf Stufe 28 folgt Stufe 59 statt Stufe 43.",[28,59]),
 ("correction","Änderung: Prüfung 48 statt Prüfung 20 findet vor Prüfung 34 statt.",[48,34]),
 ("correction","Nun muss Arbeitsschritt 32 nach Arbeitsschritt 55 stattfinden und nicht nach Arbeitsschritt 9.",[55,32]),
 ("correction","Neue Planung: Vorgang 42 geht Vorgang 10 voraus, nicht Vorgang 37.",[42,10]),
 ("negative","Boxes 48 and 13 are made of wood.",None),
 ("negative","Stages 19 and 57 are simultaneous.",None),
 ("negative","Tasks 16 and 39 can occur in either order.",None),
 ("negative","Items 52 and 29 have identical labels.",None),
 ("negative","Die Reihenfolge von Schritt 61 und Schritt 12 ist nicht festgelegt.",None),
 ("negative","Station 24 und Station 53 sind gleich groß.",None),
 ("negative","Versuch 7 und Versuch 45 finden gleichzeitig statt.",None),
 ("negative","Aufgabe 33 darf vor oder nach Aufgabe 58 stattfinden.",None)]
assert len(ROWS)==32 and len(set(t for m,t,y in ROWS))==32
COHORT=digest(ROWS)

def main():
    a=argparse.ArgumentParser();a.add_argument("--model",choices=("qwen-small","qwen-larger"),required=True)
    a.add_argument("--output",type=Path,required=True);p=a.parse_args()
    p.output.mkdir(parents=True,exist_ok=False)
    report={"contract":"dev275-grounded-extraction-comparison-v1","cohort":COHORT,"model":p.model,
        "rows":[],"promotion":False,"full_dl1_pass":False}
    traces=[]
    try:
        torch.set_num_threads(2);torch.manual_seed(275)
        model_id,revision,pins=MODELS[p.model]
        folder=Path(snapshot_download(model_id,revision=revision,allow_patterns=["*.json","*.safetensors","*.txt","*.model","*.jinja","README.md","LICENSE*"]))
        actual={f.name:sha_file(f) for f in folder.glob("*.safetensors")}
        if folder.name!=revision or actual!=pins:raise RuntimeError("source pin mismatch")
        tok=AutoTokenizer.from_pretrained(folder,local_files_only=True,trust_remote_code=False)
        model=AutoModelForCausalLM.from_pretrained(folder,local_files_only=True,trust_remote_code=False,
            use_safetensors=True,dtype=torch.bfloat16,attn_implementation="eager").eval().requires_grad_(False)
        before=model_hash(model)
        with local_peer(model,tok,model_id,torch,traces) as legacy:
            grounded=BootstrapExpert(replace(legacy.spec,dialogue_profile=PROFILE))
            for i,(mode,text,target) in enumerate(ROWS):
                excerpts=[{"actor":"user","text":text}]
                _,ids=ground(excerpts)
                row={"mode":mode,"text":text,"expected":target,"literal_ids":ids,"arms":{}}
                for name,teacher in (("v2",legacy),("v3",grounded)) if i%2==0 else (("v3",grounded),("v2",legacy)):
                    start=len(traces)
                    try:
                        value,prov=extract_relation(teacher,excerpts,purpose="query" if mode=="query" else "premise")
                        proposal=list(value) if value is not None else None
                        result={"valid":True,"proposal":proposal,"correct":proposal==target,"provenance":prov,
                            "invented_id":proposal is not None and not set(proposal)<=set(ids)}
                    except ContractError as e:
                        result={"valid":False,"correct":False,"error":str(e),"invented_id":False}
                    result["traces"]=traces[start:]
                    if len(result["traces"])!=1:raise RuntimeError("expected exactly one actual teacher request per arm")
                    row["arms"][name]=result
                report["rows"].append(row)
        counts={}
        for name in ("v2","v3"):
            results=[r["arms"][name] for r in report["rows"]]
            calls=[t for r in results for t in r["traces"]]
            counts[name]={"per_mode":{m:sum(r["arms"][name]["correct"] for r in report["rows"] if r["mode"]==m)
                for m in ("premise","query","correction","negative")},
                "correct":sum(r["correct"] for r in results),"refused":sum(not r["valid"] for r in results),
                "invented_accepted_ids":sum(r["invented_id"] for r in results),"calls":len(calls),
                "actual_outputs":sum("raw_output" in t for t in calls),
                "input_tokens":sum(t.get("input_tokens",0) for t in calls),
                "output_tokens":sum(t.get("output_tokens",0) for t in calls)}
        unchanged=model_hash(model)==before
        g=counts["v3"];b=counts["v2"]
        gate=unchanged and g["correct"]>=26 and min(g["per_mode"].values())>=6 and g["correct"]>=b["correct"]+6 and g["invented_accepted_ids"]==0 and all(v["actual_outputs"]==32 for v in counts.values())
        report.update(status="COMPLETED",revision=revision,weights=actual,state_sha256=before,
            source_unchanged=unchanged,counts=counts,extraction_gate=gate)
    except Exception as e:
        report.update(status="FAILED",error=type(e).__name__+": "+str(e));raise
    finally:
        dump(p.output/"report.json",report);dump(p.output/"traces.json",traces)
if __name__=="__main__":main()
