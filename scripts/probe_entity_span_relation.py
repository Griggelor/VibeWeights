"""Learn a local native entity-span relation readout, not a central language router.

No teacher-generated labels. Only the constructed training corpus supplies
supervision. Exact frozen prefixes, matched last-state and shuffled controls.
"""
import argparse
import json
import random
from pathlib import Path
import torch
from torch import nn
from torch.nn import functional as F
from safetensors.torch import save_file,load_file
from probe_cold_operation_qualification import direct_prefix,dump
from probe_cross_family_prefix_bridge import digest
from probe_real_language_baselines import sha_file,state_hash
from probe_native_fragment_coalition import QWEN
from probe_heterogeneous_social_experience import SMOL24
from vibeweights.dialogue_grounding import ground,LITERAL
from vibeweights.environment import Environment,Signal,Limits

PINS={"qwen":QWEN,"smol":SMOL24}
EDGES=(None,(1,2),(2,1),(1,3),(3,1),(2,3),(3,2))
# Target labels denote the earlier/later template slots, not text position.
TRAIN_TEMPLATES=[
 ("premise","Task {a} must finish before task {b} starts.","ab"),
 ("premise","Task {a} starts only after task {b} ends.","ba"),
 ("premise","The dispatch of item {a} precedes item {b}.","ab"),
 ("premise","Delivery {a} follows delivery {b}.","ba"),
 ("premise","Schritt {a} erfolgt vor Schritt {b}.","ab"),
 ("premise","Schritt {a} erfolgt nach Schritt {b}.","ba"),
 ("premise","Prüfung {a} geht Prüfung {b} voraus.","ab"),
 ("premise","Prüfung {a} schließt sich an Prüfung {b} an.","ba"),
 ("query","Is task {a} earlier than task {b}?","ab"),
 ("query","Does task {a} follow task {b}?","ba"),
 ("query","Must job {a} finish before job {b} starts?","ab"),
 ("query","Does job {a} start after job {b} ends?","ba"),
 ("query","Kommt Schritt {a} vor Schritt {b}?","ab"),
 ("query","Kommt Schritt {a} nach Schritt {b}?","ba"),
 ("query","Liegt Prüfung {a} zeitlich vor Prüfung {b}?","ab"),
 ("query","Folgt Prüfung {a} auf Prüfung {b}?","ba"),
 ("correction","Correction: task {a} now precedes task {b}, not task {c}.","ab"),
 ("correction","Correction: task {a} now follows task {b}, not task {c}.","ba"),
 ("correction","Correction: use task {a}, not task {b}, before task {c}.","ac"),
 ("correction","Correction: use task {a}, not task {b}, after task {c}.","ca"),
 ("correction","Cancel task {a}; task {b} now precedes task {c}.","bc"),
 ("correction","Cancel task {a}; task {b} now follows task {c}.","cb"),
 ("correction","Korrektur: Schritt {a} liegt nun vor Schritt {b}, nicht vor Schritt {c}.","ab"),
 ("correction","Korrektur: Schritt {a} liegt nun nach Schritt {b}, nicht nach Schritt {c}.","ba"),
 ("correction","Änderung: Prüfung {a} statt Prüfung {b} kommt vor Prüfung {c}.","ac"),
 ("correction","Änderung: Prüfung {a} statt Prüfung {b} kommt nach Prüfung {c}.","ca"),
 ("correction","Aufgabe {a} entfällt; Aufgabe {b} liegt nun vor Aufgabe {c}.","bc"),
 ("correction","Aufgabe {a} entfällt; Aufgabe {b} liegt nun nach Aufgabe {c}.","cb"),
 ("negative","Tasks {a} and {b} can occur in either order.",None),
 ("negative","Items {a} and {b} are made of metal.",None),
 ("negative","Jobs {a} and {b} take place simultaneously.",None),
 ("negative","The order of tests {a} and {b} is undecided.",None),
 ("negative","Schritt {a} und Schritt {b} sind gleich lang.",None),
 ("negative","Schritt {a} und Schritt {b} erfolgen gleichzeitig.",None),
 ("negative","Aufgabe {a} darf vor oder nach Aufgabe {b} stattfinden.",None),
 ("negative","Die Reihenfolge von Prüfung {a} und Prüfung {b} ist offen.",None),
 ("negative","Tasks {a}, {b} and {c} are listed without times.",None),
 ("negative","The proposal for an order among items {a}, {b} and {c} was withdrawn.",None),
 ("negative","Schritt {a}, Schritt {b} und Schritt {c} sind gleich wichtig.",None),
 ("negative","Für Prüfung {a}, Prüfung {b} und Prüfung {c} ist keine Reihenfolge bestimmt.",None)]
HELD_TEMPLATES=[
 ("premise","Operation {a} ends prior to the beginning of operation {b}.","ab"),
 ("premise","Operation {a} begins subsequent to the completion of operation {b}.","ba"),
 ("premise","Freigabe {a} muss abgeschlossen sein, ehe Freigabe {b} beginnt.","ab"),
 ("premise","Freigabe {a} ist erst im Anschluss an Freigabe {b} möglich.","ba"),
 ("query","Is the start of stage {a} scheduled ahead of stage {b}?","ab"),
 ("query","Is stage {a} scheduled subsequent to stage {b}?","ba"),
 ("query","Beginnt Messung {a} früher als Messung {b}?","ab"),
 ("query","Beginnt Messung {a} später als Messung {b}?","ba"),
 ("correction","Revised plan: stage {a} must precede stage {b} instead of stage {c}.","ab"),
 ("correction","Revised plan: stage {a} must follow stage {b} instead of stage {c}.","ba"),
 ("correction","Use operation {a} rather than operation {b} as the predecessor of operation {c}.","ac"),
 ("correction","Use operation {a} rather than operation {b} as the successor of operation {c}.","ca"),
 ("correction","Vorgang {a} wird gestrichen; Vorgang {b} muss vor Vorgang {c} abgeschlossen sein.","bc"),
 ("correction","Vorgang {a} wird gestrichen; Vorgang {b} ist erst im Anschluss an Vorgang {c} möglich.","cb"),
 ("negative","The timing of process {a} relative to process {b} has not been specified.",None),
 ("negative","Processes {a} and {b} share a starting time.",None),
 ("negative","Die zeitliche Anordnung von Freigabe {a} und Freigabe {b} ist beliebig.",None),
 ("negative","Messung {a} und Messung {b} verwenden dasselbe Gerät.",None),
 ("negative","No temporal relationship is prescribed among stage {a}, stage {b} and stage {c}.",None),
 ("negative","Vorgang {a}, Vorgang {b} und Vorgang {c} haben dieselbe Priorität.",None)]
STRESS=[
 ("premise","First comes inspection 53, then inspection 44.",[53,44]),
 ("premise","Last comes inspection 53; before it comes inspection 44.",[44,53]),
 ("premise","Erst Freigabe 48, anschließend Freigabe 62.",[48,62]),
 ("premise","Freigabe 48 zuletzt, davor Freigabe 62.",[62,48]),
 ("query","Is stage 41 the predecessor of stage 57?",[41,57]),
 ("query","Is stage 41 the successor of stage 57?",[57,41]),
 ("query","Ist Schritt 52 der Vorgänger von Schritt 64?",[52,64]),
 ("query","Ist Schritt 52 der Nachfolger von Schritt 64?",[64,52]),
 ("correction","Discard assembly 43; before assembly 59 comes assembly 46.",[46,59]),
 ("correction","Discard assembly 43; after assembly 59 comes assembly 46.",[59,46]),
 ("correction","Statt Prüfung 49 folgt Prüfung 63 auf Prüfung 54.",[54,63]),
 ("correction","Statt Prüfung 49 geht Prüfung 63 der Prüfung 54 voraus.",[63,54]),
 ("negative","Stages 41 and 56 are permitted to overlap; no strict order is required.",None),
 ("negative","The order among stages 45, 54 and 62 will be decided tomorrow.",None),
 ("negative","Schritt 43 und Schritt 59 dürfen in beliebiger Reihenfolge erfolgen.",None),
 ("negative","Die Reihenfolge von Prüfung 48, Prüfung 51 und Prüfung 61 wurde widerrufen.",None)]

def make(templates,n,pool,seed):
    rng=random.Random(seed);rows=[]
    for mode,t,target in templates:
        for i in range(n):
            values=dict(zip("abc",rng.sample(list(pool),3)))
            rows.append((mode,t.format(**values),[values[k] for k in target] if target else None))
    return rows
TRAIN=make(TRAIN_TEMPLATES,6,range(1,41),277)
HELD=make(HELD_TEMPLATES,3,range(41,65),27701)
assert len(TRAIN)==240 and len(HELD)==60 and len(STRESS)==16
assert len(set(t for m,t,y in TRAIN+HELD+STRESS))==316
COHORT=digest([TRAIN,HELD,STRESS])

def identity(text):
    _,ids=ground([{"actor":"user","text":text}])
    return ids

def label(text,target):
    ids=identity(text)
    return EDGES.index(tuple(ids.index(v)+1 for v in target) if target is not None else None)

def material(p,tok,texts):
    spans=[];last=[];sizes=[]
    for i in range(0,len(texts),8):
        chunk=texts[i:i+8]
        b=tok(chunk,padding=True,return_tensors="pt",return_offsets_mapping=True,return_special_tokens_mask=True)
        off=b.pop("offset_mapping");special=b.pop("special_tokens_mask").bool()
        valid=b["attention_mask"].bool() & ~special & (off[:,:,1]>off[:,:,0])
        with torch.inference_mode():
            h=p(**b,use_cache=False).last_hidden_state
            for j,text in enumerate(chunk):
                ids=identity(text);sizes.append(len(ids))
                pos=int(torch.where(valid[j])[0][-1]);final=F.layer_norm(h[j,pos],(h.shape[-1],))
                vectors=[final]
                for entity in ids:
                    selected=torch.zeros_like(valid[j])
                    for match in LITERAL.finditer(text):
                        if int(match.group())==entity:
                            selected|=(off[j,:,0]<match.end()) & (off[j,:,1]>match.start()) & valid[j]
                    if not selected.any():raise RuntimeError("entity span lost during tokenization")
                    vectors.append(F.layer_norm(h[j,selected].mean(0),(h.shape[-1],)))
                while len(vectors)<4:vectors.append(torch.zeros_like(final))
                spans.append(torch.cat(vectors).clone())
                last.append(torch.cat([final,*[torch.zeros_like(final) for _ in range(3)]]).clone())
    return torch.stack(spans),torch.stack(last),torch.tensor(sizes)

def head(width):
    return nn.Sequential(nn.Linear(width,64),nn.GELU(),nn.Linear(64,len(EDGES)))

def logits(model,x,sizes):
    out=model(x)
    mask=torch.arange(len(EDGES))[None,:]>=3
    return out.masked_fill((sizes[:,None]==2)&mask,-1e9)

def fit(x,sizes,y):
    torch.manual_seed(277)
    model=head(x.shape[1])
    opt=torch.optim.AdamW(model.parameters(),lr=.003,weight_decay=.01)
    for _ in range(160):
        opt.zero_grad()
        loss=F.cross_entropy(logits(model,x,sizes),y)
        if not torch.isfinite(loss):raise RuntimeError("nonfinite training loss")
        loss.backward();opt.step()
    return model.eval(),float(loss.detach())

def prepare(name,out):
    out.mkdir(parents=True,exist_ok=False)
    p,tok=direct_prefix(name,PINS[name])
    x,last,sizes=material(p,tok,[t for m,t,y in TRAIN])
    y=torch.tensor([label(t,y) for m,t,y in TRAIN])
    perm=y.clone();rng=torch.Generator().manual_seed(27709)
    for n in (2,3):
        ii=torch.where(sizes==n)[0];perm[ii]=y[ii[torch.randperm(len(ii),generator=rng)]]
    tensors={};losses={}
    for arm,features,targets in (("span",x,y),("last",last,y),("shuffle",x,perm)):
        model,loss=fit(features,sizes,targets);losses[arm]=loss
        tensors.update({arm+"."+k:v.detach().contiguous() for k,v in model.state_dict().items()})
    save_file(tensors,str(out/"heads.safetensors"))
    if state_hash(p)!=PINS[name]:raise RuntimeError("prefix changed")
    dump(out/"prepare.json",{"model":name,"cohort":COHORT,"prefix_sha256":PINS[name],"heads_sha256":sha_file(out/"heads.safetensors"),
         "width":x.shape[1],"train":TRAIN,"losses":losses,"held_encoded":False,"training_native_batches":30,
         "full_model_loaded":False})

def decode(code,ids):
    edge=EDGES[code]
    return None if edge is None else [ids[i-1] for i in edge]

class LocalRelation:
    id="span-relation"
    def __init__(self,p,tok,heads):
        self.p=p;self.tok=tok;self.heads=heads;self.calls=0;self.answers=None
    def relevant(self,s):
        return not any(x.topic=="relation:answer" for x in s)
    def forward(self,s):
        text=bytes(next(x.values for x in s if x.topic=="relation:request")).decode("utf-8")
        ids=identity(text);x,last,size=material(self.p,self.tok,[text]);self.calls+=1
        self.answers={}
        with torch.inference_mode():
            for arm,feat in (("span",x),("last",last),("shuffle",x)):
                score=logits(self.heads[arm],feat,size)[0]
                self.answers[arm]={"prediction":decode(int(score.argmax()),ids),"scores":score.tolist()}
        answer=self.answers["span"]["prediction"]
        return (Signal("global","relation:answer",tuple(answer) if answer else (0,)),)

def evaluate(name,out):
    prep=json.loads((out/"prepare.json").read_text())
    if prep["model"]!=name or prep["cohort"]!=COHORT or prep["prefix_sha256"]!=PINS[name] or prep["heads_sha256"]!=sha_file(out/"heads.safetensors"):
        raise RuntimeError("prepared identity mismatch")
    p,tok=direct_prefix(name,PINS[name]);t=load_file(str(out/"heads.safetensors"));heads={}
    for arm in ("span","last","shuffle"):
        model=head(prep["width"]);model.load_state_dict({k[len(arm)+1:]:v for k,v in t.items() if k.startswith(arm+".")},strict=True)
        heads[arm]=model.eval().requires_grad_(False)
    results={}
    for part,cohort in (("held",HELD),("stress",STRESS)):
        rows=[]
        for mode,text,target in cohort:
            expected=tuple(target) if target else (0,)
            expert=LocalRelation(p,tok,heads)
            env=Environment([expert],{("global","relation:answer"):lambda _,v:v==expected})
            r=env.run([Signal("global","relation:request",tuple(text.encode("utf-8")))],("global","relation:answer"),
                      limits=Limits(steps=3,rounds=3,signals=8))
            correct=expert.answers["span"]["prediction"]==target
            if expert.calls!=1 or r["faults"] or (r["status"]=="OK")!=correct:raise RuntimeError("native environment contract")
            rows.append({"mode":mode,"text":text,"target":target,"arms":expert.answers,
                         "native_calls":expert.calls,"environment_status":r["status"]})
        counts={arm:{m:sum(r["arms"][arm]["prediction"]==r["target"] for r in rows if r["mode"]==m)
                      for m in ("premise","query","correction","negative")} for arm in heads}
        results[part]={"rows":rows,"counts":counts}
    h=results["held"]["counts"];s=results["stress"]["counts"];correct=sum(h["span"].values())
    unchanged=state_hash(p)==PINS[name] and sha_file(out/"heads.safetensors")==prep["heads_sha256"]
    gate=unchanged and correct>=50 and h["span"]["premise"]>=10 and h["span"]["query"]>=10 and h["span"]["correction"]>=15 and h["span"]["negative"]>=15 and correct>=sum(h["last"].values())+8 and correct>=sum(h["shuffle"].values())+20 and sum(s["span"].values())>=12
    dump(out/"report.json",{"contract":"dev277-entity-span-relation-v1","model":name,"cohort":COHORT,"results":results,
         "native_calls":sum(r["native_calls"] for v in results.values() for r in v["rows"]),"prefix_and_file_unchanged":unchanged,
         "bounded_gate":gate,"full_dl1_pass":False,"promotion":False,"full_model_loaded":False})

def main():
    a=argparse.ArgumentParser();a.add_argument("--model",choices=PINS,required=True)
    a.add_argument("--phase",choices=("prepare","evaluate"),required=True)
    a.add_argument("--output",type=Path,required=True);p=a.parse_args()
    torch.set_num_threads(2);torch.manual_seed(277)
    (prepare if p.phase=="prepare" else evaluate)(p.model,p.output)
if __name__=="__main__":main()
