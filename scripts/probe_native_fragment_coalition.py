"""Actual frozen two-fragment coalition with independent local inference.
Structured input slots and explicit formal composition, not emergent grouping.
Zero is a task-defined no-operation result, not calibrated confidence.
"""
import argparse
from pathlib import Path
import torch
from safetensors.torch import load_file
from probe_cold_operation_qualification import direct_prefix,batch_encode,dump
from probe_cold_prefix_confirmation import direct_receiver_prefix,load_fit
from probe_cross_family_prefix_bridge import apply,digest
from probe_real_language_baselines import sha_file,state_hash
from vibeweights.environment import Environment,Signal,Limits

BRIDGE="88b2aea8f101bd48c093654308d54c65b5c42f46bc459f4f7a73193be7cd0ad5"
HEAD="3a85cdad28e4d36ff42bee52953dd49a9a858bc2cb828f24281419e454d461c4"
SMOL="8c1599934f0277a84263ea2443681b77aea5e8dcfbd796c6acc48fdbafee6772"
QWEN="48138f9205a2836e38d97614261f0fb45f04e64aa847d060c8e9210caddb87cd"
BASE=(("I found the architecture enchanting.",1),
      ("The service struck me as extraordinary.",1),
      ("The artwork was truly astonishing.",1),
      ("My verdict on the expedition was favorable.",1),
      ("The accommodation struck me as dreadful.",-1),
      ("The broadcast was utterly insufferable.",-1),
      ("I found the banquet unsatisfactory.",-1),
      ("My verdict on the workshop was unfavorable.",-1))
OPS=(("Leave the polarity in its present form.",1),
     ("The proposed inversion was rejected; preserve the setting.",1),
     ("Use the initial direction without alteration.",1),
     ("Replace the original sign with its opposite.",-1),
     ("The proposed preservation was rejected; invert the setting.",-1),
     ("Make the resulting direction contrary to its initial direction.",-1),
     ("Both inversion and preservation have been proposed but no choice was made.",0),
     ("The sign is known; its subsequent transformation has not been decided.",0),
     ("You may preserve or reverse the current polarity, with neither required.",0))
COHORT=digest([BASE,OPS])
CLASSES=(-1,0,1)

def get(s,topic):
    return next((x.values for x in s if x.scope=="global" and x.topic==topic),None)

def lexical_payload(tok,text):
    b=tok([text],return_tensors="pt",return_offsets_mapping=True,return_special_tokens_mask=True)
    offsets=b.pop("offset_mapping")[0].tolist()
    special=b.pop("special_tokens_mask")[0].bool().tolist()
    pos=[i for i,(a,z) in enumerate(offsets) if not special[i] and any(c.isalnum() for c in text[a:z])]
    if not pos:raise RuntimeError("no content token")
    return (pos[-1],*b["input_ids"][0].tolist())

def operation_payload(tok,text):
    b,pos=batch_encode(tok,[text])
    return (int(pos[0]),*b["input_ids"][0].tolist())

class LocalExpert:
    def __init__(self,id,prefix,head,kind,bridge=None):
        self.id,self.prefix,self.head,self.kind,self.bridge=id,prefix,head,kind,bridge
        self.calls=0;self.scores=None
    def relevant(self,s):
        return get(s,self.kind+":tokens") is not None and get(s,self.kind+":sign") is None
    def forward(self,s):
        pos,*ids=get(s,self.kind+":tokens")
        if type(pos) is not int or not 0<=pos<len(ids) or any(type(i) is not int or not 0<=i<self.prefix.config.vocab_size for i in ids):
            raise RuntimeError("invalid token ABI")
        x=torch.tensor([ids],dtype=torch.long)
        with torch.inference_mode():
            h=self.prefix(input_ids=x,attention_mask=torch.ones_like(x),use_cache=False).last_hidden_state[0,pos].double()
            if self.bridge is not None:h=apply(self.bridge,h)
            scores=apply(self.head,h)
        self.calls+=1;self.scores=scores.tolist()
        y=(1 if scores.item()>0 else -1) if self.kind=="lexical" else CLASSES[int(scores.argmax())]
        return (Signal("global",self.kind+":sign",(y,)),)

class FormalComposer:
    id="formal-composer"
    def relevant(self,s):
        return get(s,"lexical:sign") is not None and get(s,"operation:sign") is not None and get(s,"coalition:answer") is None
    def forward(self,s):
        return (Signal("global","coalition:answer",(get(s,"lexical:sign")[0]*get(s,"operation:sign")[0],)),)

def run_case(sm,q,bh,oh,lp,op,expected,arm):
    lex=LocalExpert("smol-lexical",sm,load_fit(bh,"receiver_head") if arm=="receiver_supervised" else load_fit(bh,"donor_head"),"lexical",
                    None if arm=="receiver_supervised" else load_fit(bh,"shuffle" if arm=="shuffle_bridge" else "paired"))
    oper=LocalExpert("qwen-operation",q,load_fit(oh,"shuffle" if arm=="shuffle_operation" else "operation"),"operation")
    experts=[]
    if arm!="without_lexical":experts.append(lex)
    if arm!="without_operator":experts.append(oper)
    if arm!="without_composer":experts.append(FormalComposer())
    validators={("global","lexical:sign"):lambda _,v:v in ((-1,),(1,)),
                ("global","operation:sign"):lambda _,v:v in ((-1,),(0,),(1,)),
                ("global","coalition:answer"):lambda _,v:v==(expected,)}
    result=Environment(experts,validators).run([Signal("global","lexical:tokens",lp),Signal("global","operation:tokens",op)],
        ("global","coalition:answer"),limits=Limits(steps=12,rounds=6,signals=24))
    raw={k:[h["values"][0] for h in result["hypotheses"] if h["topic"]==k] for k in ("lexical:sign","operation:sign","coalition:answer")}
    if result["faults"] or lex.calls!=int(arm!="without_lexical") or oper.calls!=int(arm!="without_operator"):
        raise RuntimeError("unexpected native execution: "+str(result))
    ok=result["status"]=="OK"
    if ok!=(raw["coalition:answer"]==[expected]):raise RuntimeError("oracle mismatch")
    return {"ok":ok,"raw":raw,"status":result["status"],"trace":result["trace"],
            "lexical_calls":lex.calls,"operation_calls":oper.calls,"lexical_scores":lex.scores,"operation_scores":oper.scores}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--bridge",type=Path,required=True);p.add_argument("--head",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=False)
    report={"contract":"dev259-native-fragment-coalition-v1","cohort":COHORT,
            "bridge_sha256":BRIDGE,"operation_head_sha256":HEAD,"full_assimilation_pass":False,
            "emergent_group_pass":False,"promotion":False}
    try:
        torch.set_num_threads(2);torch.manual_seed(259)
        if sha_file(a.bridge)!=BRIDGE or sha_file(a.head)!=HEAD:raise RuntimeError("learned artifact pin mismatch")
        bh=load_file(str(a.bridge));oh=load_file(str(a.head))
        sm,st,_=direct_receiver_prefix("smol",SMOL)
        q,qt=direct_prefix("qwen",QWEN)
        arms=("paired","shuffle_bridge","receiver_supervised","shuffle_operation","without_lexical","without_operator","without_composer")
        rows=[]
        for i,(base,b) in enumerate(BASE):
            lp=lexical_payload(st,base)
            for j,(operation,o) in enumerate(OPS):
                op=operation_payload(qt,operation)
                row={"base_index":i,"operation_index":j,"base":base,"operation":operation,"lexical_label":b,"operation_label":o,"label":b*o,
                     "arms":{arm:run_case(sm,q,bh,oh,lp,op,b*o,arm) for arm in arms}}
                rows.append(row)
        counts={arm:sum(r["arms"][arm]["ok"] for r in rows) for arm in arms}
        local_lex=sum(all(r["arms"]["paired"]["raw"]["lexical:sign"]==[BASE[i][1]] for r in rows if r["base_index"]==i) for i in range(len(BASE)))
        local_op=sum(all(r["arms"]["paired"]["raw"]["operation:sign"]==[OPS[j][1]] for r in rows if r["operation_index"]==j) for j in range(len(OPS)))
        unknown=[r for r in rows if r["operation_label"]==0]
        false_commits=sum(r["arms"]["paired"]["raw"]["coalition:answer"]!=[0] for r in unknown)
        unchanged=state_hash(sm)==SMOL and state_hash(q)==QWEN
        gate=unchanged and local_lex>=7 and local_op>=8 and counts["paired"]>=60 and false_commits<=2 and counts["paired"]>=counts["shuffle_operation"]+12 and all(counts[k]==0 for k in ("without_lexical","without_operator","without_composer"))
        report.update(status="COMPLETED",rows=rows,counts=counts,held_count=len(rows),local_lexical_correct=local_lex,
                      local_operation_correct=local_op,false_commits=false_commits,unknown_count=len(unknown),prefixes_unchanged=unchanged,
                      bounded_cooperation_gate=gate,bridge_advantage=counts["paired"]-counts["shuffle_bridge"],
                      full_model_loaded=False,original_weight_updates=0,
                      native_calls=sum(v["lexical_calls"]+v["operation_calls"] for r in rows for v in r["arms"].values()))
    except Exception as exc:
        report.update(status="FAILED",error=type(exc).__name__+": "+str(exc));raise
    finally:dump(a.output/"report.json",report)
if __name__=="__main__":main()
