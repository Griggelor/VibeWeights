"""Independent diagnostic of local relevance information, not a population router."""
import argparse
import hashlib
from pathlib import Path
import torch
import probe_cross_family_representation_diagnostics as diag
from probe_cross_family_prefix_bridge import ridge,apply,digest
from probe_cold_operation_qualification import dump
from probe_learned_local_cooperation import bag,req_tokens
from probe_cold_operation_qualification import folder_for,tokenizer

MODES=("other","lexical","operation","combined")
TARGET={"other":(0,0),"lexical":(1,0),"operation":(0,1),"combined":(1,1)}
def cohort(pairs,frames,combined,other):
    rows=[]
    for a,b in pairs:
        for t in frames:
            rows.extend([(t.format(a=a,b=b),"lexical"),(t.format(a=b,b=a),"operation")])
        rows.extend((t.format(a=a,b=b),"combined") for t in combined)
        rows.extend((t.format(a=a,b=b),"other") for t in other)
    return rows
TRAIN=cohort(
 (("statement sentiment","requested change"),("initial opinion","directive"),("original polarity","operation"),("appraisal","transformation")),
 ("Disregard {b} and report {a}.","Classify {a} only, excluding {b}.","Assess {a} instead of {b}.","The target is {a}; not {b}."),
 ("Apply {b} to {a}.","Return the final sign after using {b} on {a}.","Combine {a} with {b}.","Determine how {b} alters {a}."),
 ("Translate {a} and {b} into Czech.","Count the letters in {a} and {b}.","Identify the adjectives in {a} and {b}.","Rewrite {a} and {b} in a formal register."))
HELD=cohort(
 (("base sentiment","instruction"),("evaluation","requested operation"),("starting sign","modification"),("source opinion","directive")),
 ("Leave {b} unexamined; classify {a}.","Return {a} without considering {b}.","Put {b} aside and assess {a}.","The required classification concerns {a}, not {b}."),
 ("Calculate the result of performing {b} on {a}.","Find the new polarity by applying {b} to {a}.","Use {a} and {b} together to produce the result.","Give the modified sign of {a} as specified by {b}."),
 ("Translate {a} and {b} into Greek.","Count the syllables in {a} and {b}.","Extract the adverbs from {a} and {b}.","Change the grammatical tense of {a} and {b}."))
STRESS=[
 ("Do not carry out the directive; report the original opinion.","lexical"),
 ("Do not assess the opinion; report the requested operation.","operation"),
 ("Rather than interpreting the instruction, classify the evaluation.","lexical"),
 ("Rather than interpreting the evaluation, classify the instruction.","operation"),
 ("The base sentiment alone is the desired result.","lexical"),
 ("The operation alone is the desired result.","operation"),
 ("The requested transformation must be ignored when assessing the source opinion.","lexical"),
 ("The source opinion must be ignored when assessing the requested transformation.","operation"),
 ("Neither input is sufficient on its own; apply the change to the original sign.","combined"),
 ("Report the sign that would remain after executing the directive.","combined"),
 ("Determine the outcome, not just the input or the operation.","combined"),
 ("Use the specified operation to transform the initial appraisal.","combined"),
 ("Identify the grammatical subject rather than the polarity.","other"),
 ("Count the punctuation instead of evaluating the sentiment.","other"),
 ("Translate the directive without executing or classifying it.","other"),
 ("Rewrite the evaluation without judging whether it is positive.","other")]
assert len(TRAIN)==len(HELD)==64 and len(STRESS)==16
assert len(set(t for t,m in TRAIN+HELD+STRESS))==144
COHORT=digest([TRAIN,HELD,STRESS])

def normalize(x):
    return torch.nn.functional.normalize(x,dim=1)

def check(train,held,stress,train_y,shuffle_y):
    fit=ridge(train,train_y);control=ridge(train,shuffle_y)
    out={}
    for name,x,rows in (("held",held,HELD),("stress",stress,STRESS)):
        scores=apply(fit,x);sh=apply(control,x)
        target=torch.tensor([TARGET[m] for t,m in rows])
        pred=(scores>.5).int();shpred=(sh>.5).int()
        ok=(pred==target).all(1);sc=(shpred==target).all(1)
        out[name]={"correct":int(ok.sum()),"shuffle_correct":int(sc.sum()),
          "per_mode":{m:sum(bool(v) for v,(_,k) in zip(ok,rows) if k==m) for m in MODES},
          "per_role":[int((pred[:,i]==target[:,i]).sum()) for i in range(2)],
          "scores":scores.tolist(),"predictions":pred.tolist(),"shuffle_scores":sh.tolist(),"shuffle_predictions":shpred.tolist()}
    h=out["held"];s=out["stress"]
    out["diagnostic_gate"]=h["correct"]>=56 and min(h["per_mode"].values())>=13 and h["correct"]>=h["shuffle_correct"]+16 and s["correct"]>=13
    return out

def main():
    p=argparse.ArgumentParser();p.add_argument("--model",choices=("qwen","smol"),required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=False)
    report={"contract":"dev270-request-representation-v1","model":a.model,"cohort":COHORT,
            "train":TRAIN,"held":HELD,"stress":STRESS,"promotion":False,"full_assimilation_pass":False}
    try:
        torch.set_num_threads(2);torch.manual_seed(270)
        diag.PARTS={k:[t for t,m in v] for k,v in (("train",TRAIN),("held",HELD),("stress",STRESS))}
        f,source=diag.capture(a.model);report["source"]=source
        y=torch.tensor([TARGET[m] for t,m in TRAIN],dtype=torch.float64)
        perm=torch.randperm(len(y),generator=torch.Generator().manual_seed(270))
        tok=tokenizer(folder_for(a.model))
        b={k:torch.stack([bag(req_tokens(tok,t)) for t in diag.PARTS[k]]) for k in diag.PARTS}
        report["bag"]=check(b["train"],b["held"],b["stress"],y,y[perm])
        cells=[]
        for layer in diag.LAYERS:
            for pool in diag.POOLS:
                k=(layer,pool);x=f["train"][k];mean=x.mean(0)
                mat=torch.randn((x.shape[1],64),generator=torch.Generator().manual_seed(270),dtype=torch.float64)/(64**.5)
                for representation in ("native","centered_unit","projected64_unit"):
                    def transform(v):
                        if representation=="native":return v
                        v=v-mean
                        return normalize(v@mat if representation=="projected64_unit" else v)
                    row={"layer":layer,"pool":pool,"representation":representation}
                    row.update(check(transform(x),transform(f["held"][k]),transform(f["stress"][k]),y,y[perm]))
                    cells.append(row)
        report.update(status="COMPLETED",cells=cells)
    except Exception as exc:
        report.update(status="FAILED",error=type(exc).__name__+": "+str(exc));raise
    finally:dump(a.output/"report.json",report)
if __name__=="__main__":main()
