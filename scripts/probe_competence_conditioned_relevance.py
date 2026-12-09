"""Local role-conditioned relevance probe with independent cold inference.

The descriptor says what a peer can do, not whether the request needs it.
Both heads fit identical local binary targets; only conditioning differs.
"""
import argparse
import json
from pathlib import Path
import torch
from safetensors.torch import save_file,load_file
from probe_cold_operation_qualification import direct_prefix,features,dump
from probe_cold_prefix_confirmation import fit_tensors,load_fit
from probe_cross_family_prefix_bridge import ridge,apply,digest
from probe_real_language_baselines import sha_file,state_hash
from probe_native_fragment_coalition import QWEN
from probe_heterogeneous_social_experience import SMOL24
from vibeweights.environment import Environment,Signal,Limits

PINS={"qwen":QWEN,"smol":SMOL24}
MODES=("other","lexical","operation","combined")
TARGET={"other":(0,0),"lexical":(1,0),"operation":(0,1),"combined":(1,1)}
ROLES=("lexical","operation")
DESCRIPTION={
 "lexical":"Determine the positive or negative polarity expressed by the original statement, without applying an operation.",
 "operation":"Identify the requested operation on a sign: preserve, reverse, or not specified, without judging the original statement."}
def cohort(pairs,frames,combined,other):
    rows=[]
    for a,b in pairs:
        for t in frames:
            rows.extend([(t.format(a=a,b=b),"lexical"),(t.format(a=b,b=a),"operation")])
        rows.extend((t.format(a=a,b=b),"combined") for t in combined)
        rows.extend((t.format(a=a,b=b),"other") for t in other)
    return rows
TRAIN=cohort(
 (("source appraisal","change instruction"),("statement valence","directive"),("original sentiment","transformation"),("initial evaluation","operation")),
 ("Answer about {a}; do nothing with {b}.","Restrict the classification to {a}, omitting {b}.","Identify {a} independently from {b}.","Return the category of {a} and disregard {b}."),
 ("Carry out {b} on {a} to obtain the output.","Give the final sign after modifying {a} in accordance with {b}.","Compute the result by combining {a} and {b}.","Determine the sign that follows when {b} is used on {a}."),
 ("Convert {a} and {b} into Japanese.","Extract the conjunctions from {a} and {b}.","Count the vowels in {a} and {b}.","Proofread the wording of {a} and {b}."))
HELD=cohort(
 (("original opinion","change request"),("base polarity","directive"),("source sentiment","requested transformation"),("initial appraisal","operation")),
 ("Only the category of {a} should be returned; exclude {b}.","Ignore {b} when deciding the class of {a}.","Leave {b} alone and determine {a}.","Classify {a} while deliberately avoiding any assessment of {b}."),
 ("Find the resulting sign when {b} acts upon {a}.","Apply the specified {b} to {a} and state the outcome.","Derive the final polarity by processing {a} according to {b}.","Combine {a} and {b} into a transformed sign."),
 ("Convert {a} and {b} into Hungarian.","Extract the pronouns from {a} and {b}.","Count the consonants in {a} and {b}.","Rewrite {a} and {b} in a conversational register."))
STRESS=[
 ("What is the sentiment of the statement before any transformation takes place?","lexical"),
 ("What transformation has been requested, irrespective of the sentiment?","operation"),
 ("Do not classify the directive; decide whether the original opinion is favorable.","lexical"),
 ("Do not classify the opinion; decide whether the directive requests an inversion.","operation"),
 ("The operation is irrelevant; evaluate the starting polarity.","lexical"),
 ("The starting polarity is irrelevant; evaluate the operation class.","operation"),
 ("Assess the original evaluation without executing the instruction.","lexical"),
 ("Assess the instruction without classifying the original evaluation.","operation"),
 ("Determine the opinion's resulting polarity after the directive is carried out.","combined"),
 ("Report the transformed sign, not just its initial value or the operation.","combined"),
 ("Follow the requested change and return the final sentiment.","combined"),
 ("Work out the polarity obtained by using the instruction on the statement.","combined"),
 ("Check the grammar of the request rather than executing it.","other"),
 ("Translate the opinion into Romanian without assigning a polarity.","other"),
 ("Find the verb in the operation sentence without classifying the operation.","other"),
 ("Count the words in both fields without evaluating either.","other")]
assert len(TRAIN)==len(HELD)==64 and len(STRESS)==16
assert len(set(t for t,m in TRAIN+HELD+STRESS))==144
COHORT=digest([TRAIN,HELD,STRESS,DESCRIPTION])

def prompt(request,role,conditioned):
    # Fixed local self-description; neither the actual target nor an ideal
    # participant list is present. Neutral has the same question suffix.
    middle="My competence: "+DESCRIPTION[role]+"\n" if conditioned else ""
    return "Request: "+request+"\n"+middle+"Is my competence needed to fulfill this request?\nRelevance:"

def prepare(model,out):
    out.mkdir(parents=True,exist_ok=False)
    p,tok=direct_prefix(model,PINS[model])
    fits={};perm=torch.randperm(len(TRAIN),generator=torch.Generator().manual_seed(271))
    for j,role in enumerate(ROLES):
        y=torch.tensor([[float(TARGET[m][j])] for t,m in TRAIN],dtype=torch.float64)
        for arm in ("conditioned","neutral"):
            x=features(p,tok,[prompt(t,role,arm=="conditioned") for t,m in TRAIN])
            fits[role+"_"+arm]=ridge(x,y)
            if arm=="conditioned":fits[role+"_shuffle"]=ridge(x,y[perm])
    if state_hash(p)!=PINS[model]:raise RuntimeError("source changed")
    save_file(fit_tensors(fits),str(out/"heads.safetensors"))
    dump(out/"prepare.json",{"model":model,"cohort":COHORT,"prefix_sha256":PINS[model],
        "heads_sha256":sha_file(out/"heads.safetensors"),"train":TRAIN,"held_encoded":False,
        "training_text_encodings":256,"full_model_loaded":False})

class RelevanceExpert:
    def __init__(self,id,p,tok,head,role,arm,texts):
        self.id=id;self.p=p;self.tok=tok;self.head=head;self.role=role;self.arm=arm;self.texts=texts
        self.feature=None;self.score=None;self.calls=0
    def relevant(self,s):
        return not any(x.topic=="relevance:answer" for x in s)
    def forward(self,s):
        # The input is a lossless UTF-8 byte sequence, not a task or case ID.
        raw=next(x.values for x in s if x.topic=="relevance:request")
        text=bytes(raw).decode("utf-8")
        self.feature=features(self.p,self.tok,[prompt(text,self.role,self.arm=="conditioned")])[0]
        self.score=float(apply(self.head,self.feature).item());self.calls+=1
        return (Signal("global","relevance:answer",(int(self.score>.5),)),)

def evaluate(model,out):
    prep=json.loads((out/"prepare.json").read_text())
    if prep["model"]!=model or prep["cohort"]!=COHORT or prep["prefix_sha256"]!=PINS[model] or prep["heads_sha256"]!=sha_file(out/"heads.safetensors"):
        raise RuntimeError("prepared identity mismatch")
    p,tok=direct_prefix(model,PINS[model]);t=load_file(str(out/"heads.safetensors"))
    results={}
    for part,rows in (("held",HELD),("stress",STRESS)):
        records=[]
        for text,mode in rows:
            rec={"text":text,"mode":mode,"target":TARGET[mode],"roles":{}}
            for j,role in enumerate(ROLES):
                y=TARGET[mode][j];local={}
                for arm in ("conditioned","neutral"):
                    e=RelevanceExpert("local-"+role,p,tok,load_fit(t,role+"_"+arm),role,arm,None)
                    result=Environment([e],{("global","relevance:answer"):lambda _,v:v==(y,)}).run(
                        [Signal("global","relevance:request",tuple(text.encode("utf-8")))],
                        ("global","relevance:answer"),limits=Limits(steps=3,rounds=3,signals=8))
                    raw=[h["values"][0] for h in result["hypotheses"] if h["topic"]=="relevance:answer"]
                    if e.calls!=1 or len(raw)!=1 or result["faults"] or (result["status"]=="OK")!=(raw[0]==y):
                        raise RuntimeError("local inference contract")
                    local[arm]={"prediction":raw[0],"score":e.score,"native_calls":e.calls}
                    if arm=="conditioned":
                        score=float(apply(load_fit(t,role+"_shuffle"),e.feature).item())
                        local["shuffle"]={"prediction":int(score>.5),"score":score,"native_calls":0}
                rec["roles"][role]=local
            records.append(rec)
        counts={arm:{m:sum(all(r["roles"][role][arm]["prediction"]==r["target"][j] for j,role in enumerate(ROLES)) for r in records if r["mode"]==m) for m in MODES}
                for arm in ("conditioned","neutral","shuffle")}
        results[part]={"counts":counts,"rows":records}
    h=results["held"]["counts"];s=results["stress"]["counts"];score=sum(h["conditioned"].values())
    unchanged=state_hash(p)==PINS[model]
    gate=unchanged and score>=56 and min(h["conditioned"].values())>=13 and score>=sum(h["neutral"].values())+8 and score>=sum(h["shuffle"].values())+16 and sum(s["conditioned"].values())>=13
    dump(out/"report.json",{"contract":"dev271-competence-conditioned-relevance-v1","model":model,"cohort":COHORT,
        "results":results,"native_calls":sum(v["native_calls"] for p in results.values() for r in p["rows"] for role in r["roles"].values() for v in role.values()),
        "prefix_unchanged":unchanged,"full_model_loaded":False,"bounded_gate":gate,
        "full_assimilation_pass":False,"emergent_group_pass":False,"promotion":False})

def main():
    a=argparse.ArgumentParser();a.add_argument("--model",choices=PINS,required=True)
    a.add_argument("--phase",choices=("prepare","evaluate"),required=True)
    a.add_argument("--output",type=Path,required=True);p=a.parse_args()
    torch.set_num_threads(2);torch.manual_seed(271)
    (prepare if p.phase=="prepare" else evaluate)(p.model,p.output)
if __name__=="__main__":main()
