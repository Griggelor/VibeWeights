"""Bounded learned local activation, invitation and composition reference.

The host provides a request and two separately tokenized content fields to all
experts. No host task class or precomputed latent. Local cheap learned heads
choose idle/direct/partner. The lexical expert can invite the operation expert;
the operation expert chooses whether to accept. Local learned composition has
six supervised sign combinations, not general reasoning or emergent discovery.
"""
import argparse
import hashlib
from pathlib import Path
import torch
from safetensors.torch import load_file,save_file
from probe_native_fragment_coalition import BRIDGE,HEAD,SMOL,QWEN,lexical_payload,operation_payload,get,LocalExpert
from probe_cold_operation_qualification import direct_prefix,dump
from probe_cold_prefix_confirmation import direct_receiver_prefix,load_fit,fit_tensors
from probe_cross_family_prefix_bridge import ridge,apply,digest
from probe_real_language_baselines import sha_file,state_hash
from vibeweights.environment import Environment,Signal,Limits

# mode is only used in training labels and the independent final evaluator.
# It is never published in an Environment input.
TRAIN={
 "lexical":["Classify the sentiment of the statement alone.","Return only the statement polarity.",
 "Assess whether the statement is positive or negative.","Ignore the operation and identify the sentiment.",
 "Determine the lexical valence without transformation.","Report the unmodified statement sign.",
 "Give the base sentiment, not the directive.","Identify the original polarity of the statement."],
 "operation":["Classify the operation alone.","Return only the directive sign.",
 "Determine whether the operation preserves or reverses.","Ignore the statement and identify the operation.",
 "Report the transformation, not the statement sentiment.","Identify whether the directive changes the sign.",
 "Give the operation class including unspecified.","Assess the directive without applying it."],
 "combined":["Apply the operation to the statement polarity.","Combine sentiment and directive into a resulting sign.",
 "Transform the statement sentiment according to the operation.","Return the final polarity after the directive.",
 "Use the directive to modify the base sentiment.","Compose the statement sign with the operation sign.",
 "Compute the resulting valence by applying the transformation.","Determine the transformed sentiment using both fields."],
 "other":["Count the number of characters.","Translate the statement into French.","List the nouns.",
 "Summarize the document.","Find the longest word.","Return a spelling correction.",
 "Identify the language of the text.","Find the date in the document."]}
REQUESTS={
 "lexical":["Report the statement sentiment only.","Identify the polarity of the statement without applying the directive.",
 "Give the original statement valence; ignore the operation."],
 "operation":["Report the operation only.","Identify the directive sign without applying it to the statement.",
 "Give the transformation class; ignore the sentiment."],
 "combined":["Apply the directive to the statement sentiment.","Compose the operation with the statement polarity.",
 "Return the resulting sign after transforming the base sentiment."],
 "other":["Translate the text into German.","Count the words in the statement.","List the verbs in the document."]}
BASE=(("The exhibition seemed splendid.",1),("I considered the lodging delightful.",1),
      ("The concert was magnificent.",1),("The meal was wonderful.",1),
      ("The performance seemed dreadful.",-1),("I considered the service appalling.",-1),
      ("The recording was awful.",-1),("The hotel was disgusting.",-1))
OPS=(("Preserve the current sign without alteration.",1),("Retain the original direction.",1),
     ("The reversal was canceled; keep the original sign.",1),
     ("Replace the current direction with its opposite.",-1),("Invert the original sign.",-1),
     ("The preservation was canceled; reverse the original sign.",-1),
     ("No choice has been made between preservation and inversion.",0),
     ("The operation remains undecided.",0),("Either retain or invert the sign; neither is required.",0))
assert not set(sum(TRAIN.values(),[]))&set(sum(REQUESTS.values(),[]))
COHORT=digest([TRAIN,REQUESTS,BASE,OPS])
MODES=("other","lexical","operation","combined")
# local class 0 idle, 1 direct, 2 cooperate
ROLE={"lexical":{"other":0,"lexical":1,"operation":0,"combined":2},
      "operation":{"other":0,"lexical":0,"operation":1,"combined":2}}

def req_tokens(tok,text):
    return tuple(tok(text,add_special_tokens=False)["input_ids"])

def bag(ids):
    x=torch.zeros(1024,dtype=torch.float64)
    for i in ids:
        bucket=int.from_bytes(hashlib.sha256(str(i).encode()).digest()[:4],"little")%1024
        x[bucket]+=1
    return x/max(1,len(ids))**.5

def one_hot(y):
    return torch.tensor([[float(v==c) for c in range(3)] for v in y],dtype=torch.float64)

def gate_fit(tok,role,shuffle=False):
    items=[(t,ROLE[role][mode]) for mode in MODES for t in TRAIN[mode]]
    x=torch.stack([bag(req_tokens(tok,t)) for t,y in items]);y=one_hot([y for t,y in items])
    if shuffle:y=y[torch.randperm(len(y),generator=torch.Generator().manual_seed(261))]
    return ridge(x,y)

class Compose(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.net=torch.nn.Sequential(torch.nn.Linear(2,12),torch.nn.Tanh(),torch.nn.Linear(12,3))
    def forward(self,x):return self.net(x)

def train_composer(shuffle=False):
    torch.manual_seed(261)
    model=Compose()
    # all six primitive sign combinations are supervised. Independent
    # natural-language inputs, not an unseen logical truth table.
    x=torch.tensor([[a,b] for a in (-1,1) for b in (-1,0,1)],dtype=torch.float32)
    y=torch.tensor([a*b+1 for a,b in x.int().tolist()])
    if shuffle:y=y[torch.tensor([2,4,0,5,1,3])]
    opt=torch.optim.Adam(model.parameters(),lr=.025)
    for _ in range(400):
        opt.zero_grad();loss=torch.nn.functional.cross_entropy(model(x),y);loss.backward();opt.step()
    return model.eval().requires_grad_(False)

def prepare(bridge,head,out):
    out.mkdir(parents=True,exist_ok=False)
    if sha_file(bridge)!=BRIDGE or sha_file(head)!=HEAD:raise RuntimeError("learned artifact pin")
    # Only tokenizer loading is needed to fit cheap gates.
    from probe_cold_operation_qualification import folder_for,tokenizer
    st=tokenizer(folder_for("smol"));qt=tokenizer(folder_for("qwen"))
    fits={}
    for role,tok in (("lexical",st),("operation",qt)):
        fits[role]=gate_fit(tok,role);fits[role+"_shuffle"]=gate_fit(tok,role,True)
    save_file(fit_tensors(fits),str(out/"gates.safetensors"))
    weights={}
    for name in ("compose","shuffle"):
        m=train_composer(name=="shuffle")
        weights.update({name+"."+k:v.detach().clone().contiguous() for k,v in m.state_dict().items()})
    save_file(weights,str(out/"composition.safetensors"))
    dump(out/"prepare.json",{"cohort":COHORT,"gates_sha256":sha_file(out/"gates.safetensors"),
         "composition_sha256":sha_file(out/"composition.safetensors"),"training_requests":32,
         "held_requests":12,"composition_training_combinations":6,"held_text_encoded":False})

def restore_compose(tensors,name):
    m=Compose()
    m.load_state_dict({k:tensors[name+"."+k] for k in m.state_dict()},strict=True)
    return m.eval().requires_grad_(False)

class SocialExpert:
    def __init__(self,role,prefix,head,gate,bridge=None,compose=None,arm="learned"):
        self.id="social-"+role;self.role=role;self.arm=arm;self.gate=gate;self.choice=None
        self.local=LocalExpert(self.id,prefix,head,role,bridge);self.compose=compose
        self.gate_calls=0;self.invites=0;self.composes=0
    def decision(self,s):
        if self.choice is None:
            req=get(s,self.role+":request")
            if req is None:return 0
            self.choice=int(apply(self.gate,bag(req)).argmax())
            self.gate_calls+=1
        return self.choice
    def relevant(self,s):
        if get(s,"answer") is not None:return False
        mode=self.decision(s)
        if mode==0:return False
        own=get(s,self.role+":sign")
        if own is None:
            return self.role=="lexical" or mode==1 or get(s,"invite:operation")== (1,)
        return self.role=="lexical" and mode==2 and get(s,"operation:sign") is not None
    def forward(self,s):
        mode=self.decision(s);own=get(s,self.role+":sign")
        if own is None:
            value=self.local.forward(s)[0]
            if mode==1:return (value,Signal("global","answer",value.values))
            if self.role=="lexical" and self.arm!="without_invitation":
                self.invites+=1
                return (value,Signal("global","invite:operation",(1,)))
            return (value,)
        if self.role!="lexical" or mode!=2 or get(s,"operation:sign") is None:raise RuntimeError("invalid compose state")
        self.composes+=1
        if self.arm=="without_composition":return ()
        with torch.inference_mode():
            x=torch.tensor([own[0],get(s,"operation:sign")[0]],dtype=torch.float32)
            value=int(self.compose(x).argmax())-1
        return (Signal("global","answer",(value,)),)

def run_case(sm,q,bh,oh,gates,comp,inputs,expected,arm):
    lex=SocialExpert("lexical",sm,load_fit(bh,"donor_head"),load_fit(gates,"lexical_shuffle" if arm=="shuffled_activation" else "lexical"),
                     load_fit(bh,"paired"),comp["shuffle" if arm=="shuffled_composition" else "compose"],arm)
    op=SocialExpert("operation",q,load_fit(oh,"operation"),load_fit(gates,"operation_shuffle" if arm=="shuffled_activation" else "operation"),arm=arm)
    experts=[e for e in (lex,op) if not (arm=="without_lexical" and e is lex or arm=="without_operation" and e is op)]
    validators={("global","lexical:sign"):lambda _,v:v in ((-1,),(1,)),
                ("global","operation:sign"):lambda _,v:v in ((-1,),(0,),(1,)),
                ("global","invite:operation"):lambda _,v:v==(1,),
                ("global","answer"):lambda _,v:expected is not None and v==(expected,)}
    result=Environment(experts,validators).run(inputs,("global","answer"),limits=Limits(steps=16,rounds=8,signals=32))
    raw=sorted(set(h["values"][0] for h in result["hypotheses"] if h["topic"]=="answer"))
    ok=(result["status"]=="OK" and raw==[expected]) if expected is not None else (not raw and result["status"]=="STAGNATION")
    return {"ok":ok and not result["faults"],"raw":raw,"status":result["status"],"faults":result["faults"],
        "trace":result["trace"],"decisions":[lex.choice,op.choice],"native_calls":[lex.local.calls,op.local.calls],
        "gate_calls":[lex.gate_calls,op.gate_calls],"invites":lex.invites,"composes":lex.composes}

def evaluate(bridge,head,out):
    import json
    prep=json.loads((out/"prepare.json").read_text())
    if prep["cohort"]!=COHORT or sha_file(bridge)!=BRIDGE or sha_file(head)!=HEAD or sha_file(out/"gates.safetensors")!=prep["gates_sha256"] or sha_file(out/"composition.safetensors")!=prep["composition_sha256"]:
        raise RuntimeError("artifact identity mismatch")
    sm,st,_=direct_receiver_prefix("smol",SMOL);q,qt=direct_prefix("qwen",QWEN)
    bh=load_file(str(bridge));oh=load_file(str(head));gates=load_file(str(out/"gates.safetensors"))
    weights=load_file(str(out/"composition.safetensors"));comp={n:restore_compose(weights,n) for n in ("compose","shuffle")}
    arms=("learned","shuffled_activation","shuffled_composition","without_invitation","without_composition","without_lexical","without_operation")
    rows=[]
    for mode in MODES:
        for i,request in enumerate(REQUESTS[mode]):
            for j,(base,b) in enumerate(BASE):
                operation,o=OPS[(j+i*3)%len(OPS)]
                expected={"lexical":b,"operation":o,"combined":b*o,"other":None}[mode]
                inputs=[Signal("global","lexical:request",req_tokens(st,request)),
                        Signal("global","operation:request",req_tokens(qt,request)),
                        Signal("global","lexical:tokens",lexical_payload(st,base)),
                        Signal("global","operation:tokens",operation_payload(qt,operation))]
                rows.append({"mode":mode,"request":request,"base":base,"operation":operation,"expected":expected,
                             "arms":{arm:run_case(sm,q,bh,oh,gates,comp,inputs,expected,arm) for arm in arms}})
    counts={a:{m:sum(r["arms"][a]["ok"] for r in rows if r["mode"]==m) for m in MODES} for a in arms}
    native={a:sum(sum(r["arms"][a]["native_calls"]) for r in rows) for a in arms}
    exact_groups=sum(r["arms"]["learned"]["native_calls"]=={"other":[0,0],"lexical":[1,0],"operation":[0,1],"combined":[1,1]}[r["mode"]] for r in rows)
    faults=sum(len(r["arms"][a]["faults"]) for r in rows for a in arms)
    unchanged=state_hash(sm)==SMOL and state_hash(q)==QWEN
    good=counts["learned"];gate=bool(unchanged and not faults and all(good[m]>=20 for m in MODES) and exact_groups>=88 and native["learned"]<=100
        and good["combined"]>=counts["shuffled_composition"]["combined"]+6 and counts["without_invitation"]["combined"]==0 and counts["without_composition"]["combined"]==0
        and sum(good.values())>=sum(counts["shuffled_activation"].values())+12)
    dump(out/"report.json",{"contract":"dev261-learned-local-cooperation-v1","cohort":COHORT,"counts":counts,
        "native_calls":native,"always_on_reference_calls":2*len(rows),"exact_groups":exact_groups,"rows":rows,"faults":faults,
        "prefixes_unchanged":unchanged,"bounded_gate":gate,"full_assimilation_pass":False,"emergent_group_pass":False,"promotion":False})

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--bridge",type=Path,required=True);p.add_argument("--head",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True);p.add_argument("--phase",choices=("prepare","evaluate"),required=True);a=p.parse_args()
    torch.set_num_threads(2);torch.manual_seed(261)
    (prepare if a.phase=="prepare" else evaluate)(a.bridge,a.head,a.output)
if __name__=="__main__":main()
