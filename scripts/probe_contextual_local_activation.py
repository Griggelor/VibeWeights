"""Independent diagnostic: cheap bag gates versus actual contextual prefix gates.

No reuse of dev261 held texts or retuning of its acceptance threshold.
Local class semantics stay idle/direct/partner. No full model or group solver.
"""
import argparse
import json
from pathlib import Path
import torch
from safetensors.torch import load_file,save_file
from probe_cold_operation_qualification import direct_prefix,features,batch_encode,dump
from probe_cold_prefix_confirmation import direct_receiver_prefix,fit_tensors,load_fit
from probe_native_fragment_coalition import QWEN,SMOL
from probe_learned_local_cooperation import bag,req_tokens,ROLE,one_hot,MODES
from probe_cross_family_prefix_bridge import ridge,apply,digest
from probe_real_language_baselines import sha_file,state_hash
from vibeweights.environment import Environment,Signal,Limits

# Same-bag contrastive pairs, with lexically disjoint frame sets where possible.
# Content terms intentionally overlap: the question is order/negation, not
# acquisition of an entirely new vocabulary.
TRAIN=[]
for a,b in (("statement","directive"),("sentiment","operation"),("valence","transformation"),("base sign","instruction")):
    for frame in ("Use {a}; disregard {b}.","Examine {a}, not {b}.",
                  "Only {a} matters; omit {b}.","Report {a} rather than {b}."):
        TRAIN += [(frame.format(a=a,b=b),"lexical"),(frame.format(a=b,b=a),"operation")]
    for frame in ("Apply {b} to {a}.","Combine {a} with {b}.",
                  "Use {b} to modify {a}.","Return the outcome of {a} after {b}."):
        TRAIN.append((frame.format(a=a,b=b),"combined"))
    for frame in ("Translate {a} and {b} into Spanish.","Count the words in {a} and {b}.",
                  "List the adjectives of {a} and {b}.","Check the spelling of {a} and {b}."):
        TRAIN.append((frame.format(a=a,b=b),"other"))
HELD=[]
for a,b in (("statement","operation"),("sentiment","directive"),("original sign","transformation")):
    for frame in ("Consider {a} and leave out {b}.","The requested output is {a}, not {b}.",
                  "Exclude {b}; focus on {a}.","Set aside {b} and return {a}."):
        HELD += [(frame.format(a=a,b=b),"lexical"),(frame.format(a=b,b=a),"operation")]
    for frame in ("Work out the resulting polarity by using {b} on {a}.",
                  "Perform {b} on {a} and give the result.",
                  "Modify {a} according to {b}.","Derive the final sign from {a} and {b} together."):
        HELD.append((frame.format(a=a,b=b),"combined"))
    for frame in ("Rewrite {a} and {b} in a formal style.",
                  "Extract the verbs in {a} and {b}.","Translate {a} and {b} into Italian.",
                  "Count the characters of {a} and {b}."):
        HELD.append((frame.format(a=a,b=b),"other"))
STRESS=[
 ("Do not use the directive; give the statement polarity.","lexical"),
 ("Do not use the statement; give the directive polarity.","operation"),
 ("Do not return the directive; report the sentiment.","lexical"),
 ("Do not return the sentiment; report the directive.","operation"),
 ("Report the base sign without changing it.","lexical"),
 ("Report the requested change without carrying it out.","operation"),
 ("Instead of reporting the original polarity, transform it as directed.","combined"),
 ("Neither field alone suffices: apply the transformation.","combined"),
 ("Return the modified sign after following the instruction.","combined"),
 ("Use the operation to change or retain the starting polarity.","combined"),
 ("Just extract the adjectives, not the sentiment.","other"),
 ("Count the tokens, not the operation sign.","other"),
 ("Translate the instructions, without following them.","other"),
 ("Rephrase the sentiment without evaluating it.","other"),
 ("Ignore the directive and assess only the base sign.","lexical"),
 ("Ignore the base sign and assess only the directive.","operation")]
COHORT=digest([TRAIN,HELD,STRESS])
assert len(TRAIN)==64 and len(HELD)==48 and len(STRESS)==16
assert len({t for t,m in TRAIN+HELD+STRESS})==128

def material(role):
    if role=="lexical":
        p,t,_=direct_receiver_prefix("smol",SMOL)
        return p,t,SMOL
    p,t=direct_prefix("qwen",QWEN)
    return p,t,QWEN

def prepare(out):
    out.mkdir(parents=True,exist_ok=False)
    fits={};pins={}
    for role in ("lexical","operation"):
        p,t,pin=material(role)
        x=features(p,t,[s for s,m in TRAIN]);y=one_hot([ROLE[role][m] for s,m in TRAIN])
        b=torch.stack([bag(req_tokens(t,s)) for s,m in TRAIN])
        perm=torch.randperm(len(TRAIN),generator=torch.Generator().manual_seed(263))
        for name,value in (("context",x),("bag",b)):
            fits[role+"_"+name]=ridge(value,y)
            fits[role+"_"+name+"_shuffle"]=ridge(value,y[perm])
        if state_hash(p)!=pin:raise RuntimeError("source changed")
        pins[role]=pin
        del p,t
    save_file(fit_tensors(fits),str(out/"activation.safetensors"))
    dump(out/"prepare.json",{"cohort":COHORT,"prefixes":pins,"head_sha256":sha_file(out/"activation.safetensors"),
         "train_count":len(TRAIN),"held_encoded_during_prepare":False})

class GateProbe:
    def __init__(self,role,p,head):
        self.id="gate-"+role;self.role=role;self.prefix=p;self.head=head
        self.calls=0;self.feature=None;self.scores=None
    def relevant(self,s):
        return not any(x.topic=="gate:answer" for x in s)
    def forward(self,s):
        pos,*ids=next(x.values for x in s if x.topic=="gate:tokens")
        if type(pos) is not int or not 0<=pos<len(ids) or any(type(i) is not int or not 0<=i<self.prefix.config.vocab_size for i in ids):
            raise RuntimeError("invalid token ABI")
        x=torch.tensor([ids],dtype=torch.long)
        with torch.inference_mode():
            h=self.prefix(input_ids=x,attention_mask=torch.ones_like(x),use_cache=False).last_hidden_state
            self.feature=h[0,pos].double().clone()
            scores=apply(self.head,self.feature)
        self.calls+=1;self.scores=scores.tolist()
        return (Signal("global","gate:answer",(int(scores.argmax()),)),)

def predict(f,x):
    s=apply(f,x);return int(s.argmax()),s.tolist()

def evaluate(out):
    prep=json.loads((out/"prepare.json").read_text())
    if prep["cohort"]!=COHORT or sha_file(out/"activation.safetensors")!=prep["head_sha256"]:
        raise RuntimeError("head/cohort identity")
    t=load_file(str(out/"activation.safetensors"))
    parts={name:[{"text":s,"mode":m,"roles":{}} for s,m in data] for name,data in (("held",HELD),("stress",STRESS))}
    arms=("context","bag","context_shuffle","bag_shuffle")
    for role in ("lexical","operation"):
        p,tok,pin=material(role)
        if prep["prefixes"][role]!=pin:raise RuntimeError("prefix identity")
        heads={a:load_fit(t,role+"_"+a) for a in arms}
        for name,rows in parts.items():
            for row in rows:
                text=row["text"];target=ROLE[role][row["mode"]]
                b,pos=batch_encode(tok,[text])
                ids=b["input_ids"][0].tolist()
                e=GateProbe(role,p,heads["context"])
                result=Environment([e],{("global","gate:answer"):lambda _,v:v==(target,)}).run(
                    [Signal("global","gate:tokens",(int(pos[0]),*ids))],("global","gate:answer"),limits=Limits(steps=3,rounds=3,signals=8))
                raw=[h["values"][0] for h in result["hypotheses"] if h["topic"]=="gate:answer"]
                if len(raw)!=1 or e.calls!=1 or result["faults"] or (result["status"]=="OK")!=(raw[0]==target):
                    raise RuntimeError("native gate inference contract")
                bx=bag(req_tokens(tok,text))
                row["roles"][role]={"expected":target,"context":{"prediction":raw[0],"scores":e.scores},
                    "native_calls":e.calls,"environment_status":result["status"],
                    "bag_feature_sha256":__import__("hashlib").sha256(bx.numpy().tobytes()).hexdigest()}
                for a in arms[1:]:
                    v,s=predict(heads[a],e.feature if a.startswith("context") else bx)
                    row["roles"][role][a]={"prediction":v,"scores":s}
        if state_hash(p)!=pin:raise RuntimeError("source changed")
        del p,tok
    results={}
    for name,rows in parts.items():
        counts={}
        for arm in arms:
            counts[arm]={m:sum(all(v[arm]["prediction"]==v["expected"] for v in r["roles"].values()) for r in rows if r["mode"]==m) for m in MODES}
        identical={}
        # Among the explicitly mirrored lexical/operation held pairs, measure
        # exact bag collision and both correct, not just aggregate accuracy.
        for role in ("lexical","operation"):
            mirrored=[]
            for i in range(0,len(rows),16):
                if name!="held":break
                for j in range(i,i+8,2):
                    a,b=rows[j],rows[j+1]
                    x,y=a["roles"][role],b["roles"][role]
                    mirrored.append((x,y))
            identical[role]={"pairs":len(mirrored),
                "same_bag":sum(x["bag_feature_sha256"]==y["bag_feature_sha256"] for x,y in mirrored),
                "context_both":sum(x["context"]["prediction"]==x["expected"] and y["context"]["prediction"]==y["expected"] for x,y in mirrored),
                "bag_both":sum(x["bag"]["prediction"]==x["expected"] and y["bag"]["prediction"]==y["expected"] for x,y in mirrored)}
        results[name]={"counts":counts,"mirrored":identical,"rows":rows}
    h=results["held"]["counts"];s=results["stress"]["counts"]
    hc=sum(h["context"].values());bc=sum(h["bag"].values());sc=sum(h["context_shuffle"].values())
    gate=hc>=42 and all(h["context"][m]>=10 for m in MODES) and hc>=bc+8 and hc>=sc+12 and sum(s["context"].values())>=12
    dump(out/"report.json",{"contract":"dev263-contextual-local-activation-v1","cohort":COHORT,
        "results":results,"native_activation_calls":2*(len(HELD)+len(STRESS)),
        "bag_activation_prefix_calls":0,"prefixes_unchanged":True,"diagnostic_gate":gate,
        "full_assimilation_pass":False,"emergent_group_pass":False,"promotion":False})

def main():
    p=argparse.ArgumentParser();p.add_argument("--phase",choices=("prepare","evaluate"),required=True)
    p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    torch.set_num_threads(2);torch.manual_seed(263)
    (prepare if a.phase=="prepare" else evaluate)(a.output)
if __name__=="__main__":main()
