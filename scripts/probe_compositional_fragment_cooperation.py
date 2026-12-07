"""Bounded two-fragment cooperation using the exact positive dev251 bridge.

Structured two-field input (statement, operation), not free-language parsing.
Real prefix features, learned local readouts, independent final oracle.
No central cognitive router, no autonomous population/group discovery claim.
"""
import argparse
import json
from pathlib import Path
import torch
from safetensors.torch import load_file, save_file
from probe_cold_prefix_confirmation import direct_receiver_prefix, encode_content, load_fit, fit_tensors
from probe_cross_family_prefix_bridge import ridge, apply, digest
from probe_real_language_baselines import sha_file, state_hash
from vibeweights.environment import Environment, Limits, Signal

LEARNED="88b2aea8f101bd48c093654308d54c65b5c42f46bc459f4f7a73193be7cd0ad5"
PREFIX={"qwen":"e0298bf735db79fc7ee92579672ad8bdf7721dd28bddab84eb831b1fea3af50b",
        "smol":"8c1599934f0277a84263ea2443681b77aea5e8dcfbd796c6acc48fdbafee6772"}
# Fresh base phrases, not dev251 held items. Labels refer to overt lexical
# polarity, not free natural-language sentiment with negation or sarcasm.
BASE=[("The accommodation was delightful.",1),("I considered the choreography splendid.",1),
      ("The sculpture seemed magnificent.",1),("The performance was excellent.",1),
      ("The exhibition seemed appalling.",-1),("I found the dessert revolting.",-1),
      ("The narration was horrendous.",-1),("The renovation was atrocious.",-1)]
# Only these training operation texts receive supervised operation labels.
OP_TRAIN=[(f"{frame.format(word=w)}.",y)
          for frame in ("Please {word} the sign","You must {word} the sign",
                        "The instruction is to {word} the sign","For the next result, {word} the sign")
          for y,words in ((1,("keep","preserve","retain","maintain","conserve","hold")),
                          (-1,("reverse","invert","negate","flip","switch","change"))) for w in words]
OPS=[("Leave the polarity unchanged.",1),("Use the existing sign as it stands.",1),
     ("Carry forward the original polarity.",1),("Do not alter the sign.",1),
     ("Use the opposite polarity.",-1),("Take the negative of the sign.",-1),
     ("Replace the sign with its opposite.",-1),("Make a sign reversal.",-1)]
COHORT=digest([BASE,OP_TRAIN,OPS])

def xy(data):
    return [t for t,y in data],torch.tensor([y for t,y in data],dtype=torch.float64).reshape(-1,1)

def get(snapshot,topic):
    return next((s.values for s in snapshot if s.scope=="global" and s.topic==topic),None)

class LexicalExpert:
    id="smol-assimilated-polarity"
    def __init__(self,head,bridge=None):
        self.head,self.bridge=head,bridge
    def relevant(self,s):
        return get(s,"composite:lexical-input") is not None and get(s,"composite:lexical-sign") is None
    def forward(self,s):
        x=torch.tensor(get(s,"composite:lexical-input"),dtype=torch.float64)
        if self.bridge is not None: x=apply(self.bridge,x)
        score=float(apply(self.head,x).item())
        return (Signal("global","composite:lexical-sign",(1 if score>0 else -1,)),)

class OperatorExpert:
    id="qwen-local-operation"
    def __init__(self,head): self.head=head
    def relevant(self,s):
        return get(s,"composite:operation-input") is not None and get(s,"composite:operation-sign") is None
    def forward(self,s):
        x=torch.tensor(get(s,"composite:operation-input"),dtype=torch.float64)
        score=float(apply(self.head,x).item())
        return (Signal("global","composite:operation-sign",(1 if score>0 else -1,)),)

class CompositionReference:
    """Explicit fixed formal rule, not learned reasoning or native semantic routing."""
    id="formal-sign-composition"
    def relevant(self,s):
        return all(get(s,t) is not None for t in ("composite:lexical-sign","composite:operation-sign")) and get(s,"composite:answer") is None
    def forward(self,s):
        a,b=get(s,"composite:lexical-sign"),get(s,"composite:operation-sign")
        return (Signal("global","composite:answer",(a[0]*b[0],)),)

def run_case(features,ops,label,experts):
    # Intermediate validators know only the ABI shape; the final independent
    # evaluator checks the result, does not inject labels or correct a head.
    validators={("global","composite:lexical-sign"):lambda _,v:v in ((1,),(-1,)),
                ("global","composite:operation-sign"):lambda _,v:v in ((1,),(-1,)),
                ("global","composite:answer"):lambda _,v:v==(label,)}
    result=Environment(experts,validators).run(
        [Signal("global","composite:lexical-input",tuple(features.tolist())),
         Signal("global","composite:operation-input",tuple(ops.tolist()))],
        ("global","composite:answer"),limits=Limits(steps=12,rounds=6,signals=24))
    raw=[h["values"][0] for h in result["hypotheses"] if h["topic"]=="composite:answer"]
    return {"ok":result["status"]=="OK" and not result["faults"],"raw":raw,
            "status":result["status"],"trace":result["trace"],"faults":result["faults"]}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--learned",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=False)
    report={"contract":"dev253-structured-two-fragment-cooperation-v1","cohort":COHORT,
            "source_bridge_sha256":LEARNED,"original_weight_updates":0,"full_assimilation_pass":False,
            "native_emergent_group_pass":False,"promotion":False}
    try:
        torch.set_num_threads(2);torch.manual_seed(253)
        if sha_file(a.learned)!=LEARNED:raise RuntimeError("dev251 bridge pin mismatch")
        t=load_file(str(a.learned))
        q,qt,_=direct_receiver_prefix("qwen",PREFIX["qwen"])
        train,labels=xy(OP_TRAIN)
        op_head=ridge(encode_content(q,qt,train),labels)
        ops,oy=xy(OPS)
        op_features=encode_content(q,qt,ops)
        report["qwen_unchanged"]=state_hash(q)==PREFIX["qwen"]
        del q,qt
        s,st,_=direct_receiver_prefix("smol",PREFIX["smol"])
        base,by=xy(BASE)
        base_features=encode_content(s,st,base)
        report["smol_unchanged"]=state_hash(s)==PREFIX["smol"]
        del s,st
        save_file(fit_tensors({"operation_head":op_head}),str(a.output/"operation.safetensors"))
        report["operation_sha256"]=sha_file(a.output/"operation.safetensors")
        donor_head=load_fit(t,"donor_head")
        paired=LexicalExpert(donor_head,load_fit(t,"paired"))
        shuffled=LexicalExpert(donor_head,load_fit(t,"shuffle"))
        supervised=LexicalExpert(load_fit(t,"receiver_head"))
        op=OperatorExpert(op_head); compose=CompositionReference()
        arms={"paired":[paired,op,compose],"shuffle":[shuffled,op,compose],
              "receiver_supervised":[supervised,op,compose],
              "without_lexical":[op,compose],"without_operator":[paired,compose],
              "without_composition":[paired,op]}
        rows=[]
        for i,b in enumerate(base_features):
            for j,o in enumerate(op_features):
                label=int(by[i].item()*oy[j].item())
                rows.append({"base":BASE[i],"operation":OPS[j],"label":label,
                             "arms":{k:run_case(b,o,label,v) for k,v in arms.items()}})
        counts={k:sum(r["arms"][k]["ok"] for r in rows) for k in arms}
        lexical=sum(int(float(apply(donor_head,apply(load_fit(t,"paired"),x)).item())>0)==int(y.item()>0)
                    for x,y in zip(base_features,by))
        operation=sum(int(float(apply(op_head,x).item())>0)==int(y.item()>0)
                      for x,y in zip(op_features,oy))
        report.update(rows=rows,counts=counts,local_lexical_correct=lexical,local_operator_correct=operation,
                      held_count=len(rows),bounded_gate=bool(report["qwen_unchanged"] and report["smol_unchanged"]
                      and lexical>=7 and operation>=7 and counts["paired"]>=48
                      and counts["paired"]>=counts["shuffle"]+8
                      and all(counts[k]==0 for k in ("without_lexical","without_operator","without_composition"))),
                      status="COMPLETED")
    except Exception as exc:
        report.update(status="FAILED",error=type(exc).__name__+": "+str(exc))
        raise
    finally:
        (a.output/"report.json").write_text(json.dumps(report,indent=2,ensure_ascii=False,allow_nan=False),encoding="utf-8")

if __name__=="__main__":
    main()
