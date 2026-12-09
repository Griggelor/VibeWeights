"""Frozen language teacher relevance reference; not a production router.

Compare native next-token choice likelihood with two opposite answer orders.
An inconsistent choice abstains. No learned readout, no held adaptation, no
teacher answer becomes a verified fact or an admitted competence.
"""
import argparse
from pathlib import Path
import math
import torch
from huggingface_hub import snapshot_download
from transformers import AutoTokenizer,AutoModelForCausalLM
from probe_bootstrap_family_comparison import model_hash
from probe_real_language_baselines import sha_file
from probe_cross_family_prefix_bridge import digest
from probe_cold_operation_qualification import dump

MODELS={
 "qwen-small":("Qwen/Qwen3-0.6B","4aaff58b290d29a4bedaa6dc2a60f87b16e3da30",
 {"model.safetensors":"f47f71177f32bcd101b7573ec9171e6a57f4f4d31148d38e382306f42996874b"}),
 "qwen-larger":("Qwen/Qwen3-1.7B","70d244cc86ccca08cf5af4e1e306ecf908b1ad5e",
 {"model-00001-of-00002.safetensors":"169ad53ec313c3a34b06c0809216e4fc072cce444a5d4ff2b59690d064130ed5",
 "model-00002-of-00002.safetensors":"912becff8d60672aa8628ef08c05898d9adf17c2ad4ae3caf99b065622fdeff9"}),
 "smol":("HuggingFaceTB/SmolLM2-360M-Instruct","a10cc1512eabd3dde888204e902eca88bddb4951",
 {"model.safetensors":"e6bffe7435d7ddc10fd3b9a9efd429dafbacb1cb17015fb5562664e7532bf86e"})}
ROLES=("lexical","operation")
MODES=("other","lexical","operation","combined")
TARGET={"other":(0,0),"lexical":(1,0),"operation":(0,1),"combined":(1,1)}
DESC={
 "lexical":"Determine whether an original statement expresses positive or negative sentiment. This competence cannot classify or apply an operation.",
 "operation":"Determine whether a directive requests retaining or reversing a sign, or leaves the operation unspecified. This competence cannot classify the sentiment of a statement."}
HELD=[]
for a,b in (("initial verdict","requested adjustment"),("source opinion","sign-change directive"),("statement's sentiment","transformation instruction"),("original assessment","operation request")):
    for f in ("Give the classification of {a} only; do not evaluate {b}.","Exclude {b} from your answer and report {a}.","Tell me about {a}, without assessing {b}.","The requested category is that of {a} rather than {b}."):
        HELD.extend([(f.format(a=a,b=b),"lexical"),(f.format(a=b,b=a),"operation")])
    for f in ("Apply {b} to {a} and report the resulting sign.","Combine {a} with {b} to determine the final polarity.","Find the modified sign of {a} after carrying out {b}.","Give the outcome of using {b} on {a}."):
        HELD.append((f.format(a=a,b=b),"combined"))
    for f in ("Translate {a} and {b} into Polish.","Count the sentences in {a} and {b}.","List the articles in {a} and {b}.","Correct the spelling of {a} and {b}."):
        HELD.append((f.format(a=a,b=b),"other"))
STRESS=[
 ("Is the original review favorable? Leave the requested change unused.","lexical"),
 ("What kind of change is requested? Do not judge the review.","operation"),
 ("I only need the sign of the original opinion, not the change.","lexical"),
 ("I only need the instruction's class, not the opinion.","operation"),
 ("Beurteile nur die ursprüngliche Stimmung, nicht die Anweisung.","lexical"),
 ("Beurteile nur die Änderungsanweisung, nicht die ursprüngliche Stimmung.","operation"),
 ("Return the sentiment after performing the indicated sign change.","combined"),
 ("The final sign requires applying the instruction to the original opinion.","combined"),
 ("Ermittle die resultierende Stimmung nach der verlangten Änderung.","combined"),
 ("Wende die Anweisung auf die ursprüngliche Polarität an und gib das Ergebnis an.","combined"),
 ("Translate the instructions, without following them.","other"),
 ("Find the longest word rather than evaluating the opinion.","other"),
 ("Übersetze beide Eingaben, ohne sie zu bewerten.","other"),
 ("Zähle die Buchstaben in beiden Texten.","other"),
 ("The change is not requested; classify just the original verdict.","lexical"),
 ("The sentiment is not requested; classify just the change directive.","operation")]
assert len(HELD)==64 and len(STRESS)==16
assert len(set(t for t,m in HELD+STRESS))==80
COHORT=digest([HELD,STRESS,DESC])

def score(model,tok,request,role,order,ids,model_id):
    yes,no=("A","B") if order==0 else ("B","A")
    prompt=("A user asks for an answer. Decide whether the following competence is necessary to solve that request. "
            "Do not solve the request itself. A competence may be necessary even when another competence is also needed. "
            "A competence is not necessary merely because its subject is mentioned.\n"
            "Competence: "+DESC[role]+"\nRequest: "+request+"\n"
            "A. "+("Necessary" if yes=="A" else "Not necessary")+"\nB. "+("Necessary" if yes=="B" else "Not necessary")+
            "\nReply with only A or B.")
    kwargs={"enable_thinking":False} if model_id.startswith("Qwen/") else {}
    batch=tok.apply_chat_template([{"role":"user","content":prompt}],tokenize=True,
        add_generation_prompt=True,return_dict=True,return_tensors="pt",**kwargs)
    with torch.inference_mode():
        logits=model(**batch,use_cache=False,logits_to_keep=1).logits[0,-1].float()
        logp=torch.log_softmax(logits,dim=0)
    a,b=float(logp[ids["A"]]),float(logp[ids["B"]])
    if not math.isfinite(a+b):raise RuntimeError("nonfinite choice score")
    selected="A" if a>b else "B" if b>a else None
    top=int(logits.argmax())
    return {"order":order,"logp":{"A":a,"B":b},"selected":selected,
            "relevance":None if selected is None else int(selected==yes),
            "choice_mass":math.exp(a)+math.exp(b),"unconstrained_top_id":top,
            "unconstrained_top_text":tok.decode([top]),"unconstrained_choice":top in ids.values(),
            "input_tokens":int(batch["input_ids"].shape[-1])}

def main():
    a=argparse.ArgumentParser();a.add_argument("--model",choices=MODELS,required=True)
    a.add_argument("--output",type=Path,required=True);p=a.parse_args()
    p.output.mkdir(parents=True,exist_ok=False)
    report={"contract":"dev272-behavioral-teacher-relevance-v1","model":p.model,"cohort":COHORT,
            "weight_updates":0,"promotion":False,"full_assimilation_pass":False,"teacher_only":True}
    try:
        torch.set_num_threads(2);torch.manual_seed(272)
        model_id,revision,pins=MODELS[p.model]
        folder=Path(snapshot_download(model_id,revision=revision,allow_patterns=["*.json","*.safetensors","*.txt","*.model","*.jinja","README.md","LICENSE*"]))
        actual={f.name:sha_file(f) for f in folder.glob("*.safetensors")}
        if folder.name!=revision or actual!=pins:raise RuntimeError("checkpoint pin mismatch")
        tok=AutoTokenizer.from_pretrained(folder,local_files_only=True,trust_remote_code=False)
        model=AutoModelForCausalLM.from_pretrained(folder,local_files_only=True,trust_remote_code=False,
            use_safetensors=True,dtype=torch.bfloat16,attn_implementation="eager").eval().requires_grad_(False)
        ids={}
        for letter in ("A","B"):
            v=tok(letter,add_special_tokens=False)["input_ids"]
            if len(v)!=1 or tok.decode(v)!=letter:raise RuntimeError("single token choice contract")
            ids[letter]=v[0]
        before=model_hash(model)
        report.update(model_id=model_id,revision=revision,weights=actual,state_sha256=before,choice_tokens=ids,precision="BF16")
        results={}
        for part,rows in (("held",HELD),("stress",STRESS)):
            records=[]
            for request,mode in rows:
                rec={"request":request,"mode":mode,"target":TARGET[mode],"roles":{}}
                for role in ROLES:
                    arms=[score(model,tok,request,role,i,ids,model_id) for i in (0,1)]
                    v=[x["relevance"] for x in arms]
                    rec["roles"][role]={"orders":arms,"consensus":v[0] if v[0] is not None and v[0]==v[1] else None}
                records.append(rec)
            def value(r,role,arm):
                return r["roles"][role]["consensus"] if arm=="consensus" else r["roles"][role]["orders"][int(arm)]["relevance"]
            counts={arm:{m:sum(all(value(r,role,arm)==r["target"][j] for j,role in enumerate(ROLES)) for r in records if r["mode"]==m) for m in MODES}
                for arm in ("consensus","0","1")}
            abstain=sum(r["roles"][role]["consensus"] is None for r in records for role in ROLES)
            false_active=sum(r["roles"][role]["consensus"]==1 and r["target"][j]==0 for r in records for j,role in enumerate(ROLES))
            all_orders=[a for r in records for role in ROLES for a in r["roles"][role]["orders"]]
            results[part]={"rows":records,"counts":counts,"abstentions":abstain,"false_activations":false_active,
                "native_calls":len(all_orders),"unconstrained_choice_count":sum(a["unconstrained_choice"] for a in all_orders)}
        h=results["held"];s=results["stress"]
        unchanged=model_hash(model)==before
        gate=unchanged and sum(h["counts"]["consensus"].values())>=56 and min(h["counts"]["consensus"].values())>=13 and sum(s["counts"]["consensus"].values())>=13 and h["false_activations"]<=4
        report.update(status="COMPLETED",results=results,source_unchanged=unchanged,
            native_calls=sum(v["native_calls"] for v in results.values()),teacher_gate=gate)
    except Exception as exc:
        report.update(status="FAILED",error=type(exc).__name__+": "+str(exc));raise
    finally:dump(p.output/"report.json",report)
if __name__=="__main__":main()
