"""Fresh three-class operation diagnostic; fixed cells, no winner promotion."""
import argparse
import json
from pathlib import Path
import torch
import probe_cross_family_representation_diagnostics as diag
from probe_cross_family_prefix_bridge import ridge,apply,digest

# Each paired template controls shared vocabulary. 0 = genuinely unspecified.
TRAIN=[]
for noun in ("sign","direction","orientation","polarity","value","result"):
    for a,b in (("retain","invert"),("preserve","reverse"),("maintain","flip")):
        TRAIN.extend([(f"Please {a} the {noun}.",1),(f"Please {b} the {noun}.",-1),
                      (f"Do not {a} the {noun}; {b} it.",-1),(f"Do not {b} the {noun}; {a} it.",1),
                      (f"Either {a} or {b} the {noun}; both are permitted.",0),
                      (f"Inspect the {noun} without deciding whether to {a} or {b} it.",0)])
HELD=[]
for noun in ("charge","heading","rotation","sense"):
    for a,b in (("conserve","negate"),("keep","switch")):
        HELD.extend([(f"The {noun} should be {a}d.",1) if a=="conserve" else (f"Keep the {noun} as it is.",1),
                      (f"The {noun} should be {b}d.",-1) if b=="negate" else (f"Switch the {noun} to its opposite.",-1),
                      (f"Rather than {a} the {noun}, {b} it.",-1),
                      (f"Rather than {b} the {noun}, {a} it.",1),
                      (f"No decision between {a} and {b} has been made for the {noun}.",0),
                      (f"Whether to {a} or {b} the {noun} is left open.",0)])
# Independent lexical holdout is not claimed for every word (some appeared in dev253).
assert len(set(t for t,y in TRAIN+HELD))==len(TRAIN+HELD)
# A single primitive comparison independent of sentiment.
STRESS=[("Do not change the heading.",1),("Change the heading.",-1),
        ("Do not reverse the charge.",1),("Reverse the charge.",-1),
        ("The direction was recorded.",0),("Either direction is acceptable.",0),
        ("Leave the rotation unchanged.",1),("Make the rotation opposite.",-1),
        ("The sign has not been specified.",0)]
CLASSES=(-1,0,1)

def fit(x,labels):
    return ridge(x,torch.tensor([[float(y==c) for c in CLASSES] for _,y in labels],dtype=torch.float64))

def predict(f,x):
    scores=apply(f,x)
    pred=torch.tensor(CLASSES)[scores.argmax(1)]
    return pred.tolist(),scores.tolist()

def metrics(pred,rows):
    return {"correct":sum(p==y for p,(_,y) in zip(pred,rows)),
            "per_class":{str(c):sum(p==y==c for p,(_,y) in zip(pred,rows)) for c in CLASSES},
            "total_by_class":{str(c):sum(y==c for _,y in rows) for c in CLASSES},
            "false_commit":sum(p!=0 and y==0 for p,(_,y) in zip(pred,rows))}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--model",choices=("qwen","smol"),required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    report={"contract":"dev255-operation-diagnostic-v1","model":a.model,
            "cohort_hash":digest([TRAIN,HELD,STRESS]),"train":TRAIN,"held":HELD,"stress":STRESS,
            "promotion":False,"full_assimilation_pass":False}
    try:
        torch.set_num_threads(2);torch.manual_seed(255)
        diag.PARTS={k:[t for t,y in v] for k,v in (("train",TRAIN),("held",HELD),("stress",STRESS))}
        features,info=diag.capture(a.model)
        report["source"]=info
        rows=[]
        shuffled=list(TRAIN)
        perm=torch.randperm(len(TRAIN),generator=torch.Generator().manual_seed(255)).tolist()
        shuffled=[(TRAIN[i][0],TRAIN[j][1]) for i,j in enumerate(perm)]
        for layer in diag.LAYERS:
            for pool in diag.POOLS:
                k=(layer,pool)
                f=fit(features["train"][k],TRAIN);s=fit(features["train"][k],shuffled)
                cell={"layer":layer,"pool":pool}
                for part,data in (("held",HELD),("stress",STRESS)):
                    pred,score=predict(f,features[part][k]);control,cs=predict(s,features[part][k])
                    cell[part]={"metrics":metrics(pred,data),"shuffle_metrics":metrics(control,data),
                                "predictions":pred,"scores":score,"shuffle_predictions":control,"shuffle_scores":cs}
                h=cell["held"]["metrics"]
                cell["diagnostic_gate"]=h["correct"]>=42 and h["per_class"]["0"]>=14 and h["false_commit"]<=2 and h["correct"]>=cell["held"]["shuffle_metrics"]["correct"]+12
                rows.append(cell)
        report.update(status="COMPLETED",cells=rows)
    except Exception as exc:
        report.update(status="FAILED",error=type(exc).__name__+": "+str(exc));raise
    finally:
        (a.output/"report.json").write_text(json.dumps(report,indent=2,ensure_ascii=False,allow_nan=False),encoding="utf-8")
if __name__=="__main__":main()
