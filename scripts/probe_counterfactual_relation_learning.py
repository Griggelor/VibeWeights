"""Matched local counterfactual learning of bounded directed relations.

Identical training data and head architectures in both learned arms.
Only the training objective differs. No semantic decisions in host at test.
"""
import argparse,json,random
from pathlib import Path
import torch
from torch.nn import functional as F
from safetensors.torch import save_file,load_file
from probe_entity_span_relation import PINS,EDGES,identity,label,material,head,logits,decode
from probe_cold_operation_qualification import direct_prefix,dump
from probe_cross_family_prefix_bridge import digest
from probe_real_language_baselines import sha_file,state_hash
from vibeweights.environment import Environment,Signal,Limits

# Each group contains a meaning contrast and two substitutions of literal IDs.
# The same textual slot is occupied by a different ID in the second substitution.
TRAIN=[
 ("premise","Shipment {a} must precede shipment {b}.","ab","Shipment {a} must follow shipment {b}.","ba"),
 ("premise","Stage {a} ends earlier than stage {b}.","ab","Stage {a} ends later than stage {b}.","ba"),
 ("premise","Montage {a} beginnt vor Montage {b}.","ab","Montage {a} beginnt nach Montage {b}.","ba"),
 ("premise","Freigabe {a} liegt zeitlich vor Freigabe {b}.","ab","Freigabe {a} liegt zeitlich hinter Freigabe {b}.","ba"),
 ("query","Does delivery {a} precede delivery {b}?","ab","Does delivery {a} follow delivery {b}?","ba"),
 ("query","Is test {a} earlier than test {b}?","ab","Is test {a} later than test {b}?","ba"),
 ("query","Findet Arbeitsschritt {a} vor Arbeitsschritt {b} statt?","ab","Findet Arbeitsschritt {a} nach Arbeitsschritt {b} statt?","ba"),
 ("query","Ist Vorgang {a} zeitlich vor Vorgang {b} vorgesehen?","ab","Ist Vorgang {a} zeitlich nach Vorgang {b} vorgesehen?","ba"),
 ("correction","Revision: item {a}, not item {b}, precedes item {c}.","ac","Revision: item {a}, not item {b}, follows item {c}.","ca"),
 ("correction","Revision: job {a} precedes job {b}; job {c} is withdrawn.","ab","Revision: job {a} no longer precedes job {b}; it precedes job {c}.","ac"),
 ("correction","Änderung: Abschnitt {a} entfällt; Abschnitt {b} liegt vor Abschnitt {c}.","bc","Änderung: Abschnitt {a} entfällt; Abschnitt {b} liegt nach Abschnitt {c}.","cb"),
 ("correction","Korrektur: Station {a} statt Station {b} liegt vor Station {c}.","ac","Korrektur: Station {b} statt Station {a} liegt nach Station {c}.","cb"),
 ("negative","Shipment {a} and shipment {b} may occur in either order.",None,"Shipment {a} and shipment {b} may occur simultaneously.",None),
 ("negative","Stage {a} and stage {b} use the same material.",None,"Stage {a} and stage {b} use different materials.",None),
 ("negative","Montage {a} und Montage {b} sind gleichzeitig möglich.",None,"Montage {a} und Montage {b} haben keine feste Reihenfolge.",None),
 ("negative","Für Freigabe {a}, Freigabe {b} und Freigabe {c} ist keine Reihenfolge bestimmt.",None,"Freigabe {a}, Freigabe {b} und Freigabe {c} sind gleich wichtig.",None)]
# New noun/template families, never fitted.
HELD=[
 ("premise","Calibration {a} is followed by calibration {b}.","ab","Calibration {a} is preceded by calibration {b}.","ba"),
 ("premise","Inspektion {a} ist vor Beginn von Inspektion {b} abzuschließen.","ab","Inspektion {a} ist erst im Anschluss an Inspektion {b} abzuschließen.","ba"),
 ("query","Is transfer {a} the predecessor of transfer {b}?","ab","Is transfer {a} the successor of transfer {b}?","ba"),
 ("query","Geht Prüfung {a} der Prüfung {b} voraus?","ab","Schließt sich Prüfung {a} an Prüfung {b} an?","ba"),
 ("correction","Replace the old successor {a} of event {b} with event {c}.","bc","Replace the old predecessor {a} of event {b} with event {c}.","cb"),
 ("correction","Neue Regelung: Bauteil {a} statt Bauteil {b} ist vor Bauteil {c} einzuplanen.","ac","Neue Regelung: Bauteil {a} statt Bauteil {b} ist hinter Bauteil {c} einzuplanen.","ca"),
 ("negative","The relative schedule of review {a} and review {b} remains unspecified.",None,"Review {a} and review {b} can overlap without a strict sequence.",None),
 ("negative","Die Reihenfolge von Versuch {a}, Versuch {b} und Versuch {c} bleibt offen.",None,"Versuch {a}, Versuch {b} und Versuch {c} haben dieselbe Dauer.",None)]
STRESS=[
 ("premise","First comes audit {a}; last comes audit {b}.","ab","Last comes audit {a}; first comes audit {b}.","ba"),
 ("query","Is the claim that release {a} comes before release {b} the question to be checked?","ab","Is the claim that release {a} comes after release {b} the question to be checked?","ba"),
 ("correction","Nicht Lieferung {a}, sondern Lieferung {b} muss vor Lieferung {c} erfolgen.","bc","Nicht Lieferung {a}, sondern Lieferung {b} muss nach Lieferung {c} erfolgen.","cb"),
 ("negative","Do not infer an order from the numbers of process {a} and process {b}.",None,"No precedence between process {a} and process {b} has been established.",None)]
MODES=("premise","query","correction","negative")

def groups(templates,n,pool,seed):
    rng=random.Random(seed);out=[];seen=set()
    for mode,t0,y0,t1,y1 in templates:
        for _ in range(n):
            for attempt in range(1000):
                values=rng.sample(list(pool),3)
                perm=[values[1],values[2],values[0]] if "{c}" in t0 else [values[1],values[0],values[2]]
                rows=[]
                for ids in (values,perm):
                    d=dict(zip("abc",ids))
                    for t,y in ((t0,y0),(t1,y1)):
                        text=t.format(**d);target=[d[k] for k in y] if y else None
                        rows.append({"mode":mode,"text":text,"target":target})
                keys={row["text"] for row in rows}
                if len(keys)==4 and not keys&seen:break
            else:raise RuntimeError("cohort construction exhausted")
            seen.update(keys)
            codes=[label(x["text"],x["target"]) for x in rows]
            assert codes[:2]==codes[2:] and (mode=="negative" or codes[0]!=codes[1])
            out.append(rows)
    return out
TRAIN_GROUPS=groups(TRAIN,4,range(1,41),279)
HELD_GROUPS=groups(HELD,3,range(41,65),27901)
STRESS_GROUPS=groups(STRESS,2,range(41,65),27902)
def flatten(g):return [r for q in g for r in q]
assert [len(x) for x in (TRAIN_GROUPS,HELD_GROUPS,STRESS_GROUPS)]==[64,24,8]
texts=[x["text"] for x in flatten(TRAIN_GROUPS+HELD_GROUPS+STRESS_GROUPS)]
assert len(texts)==len(set(texts))
COHORT=digest([TRAIN_GROUPS,HELD_GROUPS,STRESS_GROUPS])

def fit(x,sizes,y,paired):
    torch.manual_seed(279)
    m=head(x.shape[1]);opt=torch.optim.AdamW(m.parameters(),lr=.003,weight_decay=.01)
    for _ in range(160):
        opt.zero_grad();z=logits(m,x,sizes)
        ce=F.cross_entropy(z,y);loss=ce
        if paired:
            q=z.reshape(-1,4,len(EDGES));t=y.reshape(-1,4)
            # Same semantics under a change of literal IDs.
            p=q.softmax(-1)
            invariant=(p[:,:2]-p[:,2:]).square().sum(-1).mean()
            # Meaning changes must move the preference to the new edge.
            # Null/null groups only contribute the invariance term.
            valid=t[:,0]!=t[:,1]
            pos=q.gather(2,t.unsqueeze(-1)).squeeze(-1)
            opp=q.gather(2,t[:,[1,0,3,2]].unsqueeze(-1)).squeeze(-1)
            margin=F.relu(1.-pos[valid]+opp[valid]).mean()
            loss=ce+.25*invariant+.25*margin
        if not torch.isfinite(loss):raise RuntimeError("nonfinite training")
        loss.backward();opt.step()
    return m.eval(),float(loss.detach())

def prepare(name,out):
    out.mkdir(parents=True,exist_ok=False)
    p,tok=direct_prefix(name,PINS[name]);rows=flatten(TRAIN_GROUPS)
    _,x,sizes=material(p,tok,[r["text"] for r in rows])
    y=torch.tensor([label(r["text"],r["target"]) for r in rows])
    perm=y.clone();rng=torch.Generator().manual_seed(27909)
    for n in (2,3):
        ii=torch.where(sizes==n)[0];perm[ii]=y[ii[torch.randperm(len(ii),generator=rng)]]
    tensors={};losses={}
    for arm,targets,paired in (("paired",y,True),("ce",y,False),("shuffle",perm,False)):
        m,loss=fit(x,sizes,targets,paired);losses[arm]=loss
        tensors.update({arm+"."+k:v.detach().contiguous() for k,v in m.state_dict().items()})
    save_file(tensors,str(out/"heads.safetensors"))
    if state_hash(p)!=PINS[name]:raise RuntimeError("prefix changed")
    dump(out/"prepare.json",{"model":name,"cohort":COHORT,"prefix_sha256":PINS[name],
        "heads_sha256":sha_file(out/"heads.safetensors"),"width":x.shape[1],"train_groups":TRAIN_GROUPS,
        "losses":losses,"training_native_batches":32,"held_encoded":False,"full_model_loaded":False})

class Expert:
    id="paired-relation"
    def __init__(self,p,tok,heads):
        self.p=p;self.tok=tok;self.heads=heads;self.calls=0;self.answers=None
    def relevant(self,s):return not any(x.topic=="relation:answer" for x in s)
    def forward(self,s):
        text=bytes(next(x.values for x in s if x.topic=="relation:request")).decode("utf-8")
        ids=identity(text);_,x,size=material(self.p,self.tok,[text]);self.calls+=1
        self.answers={}
        with torch.inference_mode():
            for arm,m in self.heads.items():
                score=logits(m,x,size)[0];code=int(score.argmax())
                self.answers[arm]={"code":code,"prediction":decode(code,ids),"scores":score.tolist()}
        answer=self.answers["paired"]["prediction"]
        return (Signal("global","relation:answer",tuple(answer) if answer else (0,)),)

def evaluate(name,out):
    prep=json.loads((out/"prepare.json").read_text())
    if prep["model"]!=name or prep["cohort"]!=COHORT or prep["prefix_sha256"]!=PINS[name] or prep["heads_sha256"]!=sha_file(out/"heads.safetensors"):
        raise RuntimeError("prepared identity mismatch")
    p,tok=direct_prefix(name,PINS[name]);t=load_file(str(out/"heads.safetensors"));heads={}
    for arm in ("paired","ce","shuffle"):
        m=head(prep["width"]);m.load_state_dict({k[len(arm)+1:]:v for k,v in t.items() if k.startswith(arm+".")},strict=True)
        heads[arm]=m.eval().requires_grad_(False)
    results={}
    for part,cohort in (("held",HELD_GROUPS),("stress",STRESS_GROUPS)):
        groups=[]
        for group in cohort:
            rows=[]
            for row in group:
                expected=tuple(row["target"]) if row["target"] else (0,)
                e=Expert(p,tok,heads)
                result=Environment([e],{("global","relation:answer"):lambda _,v:v==expected}).run(
                    [Signal("global","relation:request",tuple(row["text"].encode("utf-8")))],
                    ("global","relation:answer"),limits=Limits(steps=3,rounds=3,signals=8))
                correct=e.answers["paired"]["prediction"]==row["target"]
                if e.calls!=1 or result["faults"] or (result["status"]=="OK")!=correct:raise RuntimeError("native environment contract")
                rows.append({**row,"arms":e.answers,"native_calls":e.calls,"environment_status":result["status"]})
            groups.append(rows)
        rows=flatten(groups)
        counts={arm:{mode:sum(r["arms"][arm]["prediction"]==r["target"] for r in rows if r["mode"]==mode) for mode in MODES} for arm in heads}
        group_correct={arm:sum(all(r["arms"][arm]["prediction"]==r["target"] for r in g) for g in groups) for arm in heads}
        invariance={arm:sum(g[0]["arms"][arm]["code"]==g[2]["arms"][arm]["code"] and g[1]["arms"][arm]["code"]==g[3]["arms"][arm]["code"] for g in groups) for arm in heads}
        results[part]={"groups":groups,"counts":counts,"all_four_correct":group_correct,"id_invariance_groups":invariance}
    h=results["held"];s=results["stress"];score=sum(h["counts"]["paired"].values())
    unchanged=state_hash(p)==PINS[name] and sha_file(out/"heads.safetensors")==prep["heads_sha256"]
    gate=unchanged and score>=82 and min(h["counts"]["paired"].values())>=20 and score>=sum(h["counts"]["ce"].values())+8 and score>=sum(h["counts"]["shuffle"].values())+24 and h["all_four_correct"]["paired"]>=18 and h["all_four_correct"]["paired"]>=h["all_four_correct"]["ce"]+3 and sum(s["counts"]["paired"].values())>=24
    dump(out/"report.json",{"contract":"dev279-counterfactual-relation-v1","model":name,"cohort":COHORT,"results":results,
         "native_calls":sum(r["native_calls"] for v in results.values() for r in flatten(v["groups"])),
         "prefix_and_file_unchanged":unchanged,"bounded_gate":gate,"full_dl1_pass":False,"promotion":False,"full_model_loaded":False})

def main():
    a=argparse.ArgumentParser();a.add_argument("--model",choices=PINS,required=True)
    a.add_argument("--phase",choices=("prepare","evaluate"),required=True)
    a.add_argument("--output",type=Path,required=True);p=a.parse_args()
    torch.set_num_threads(2);torch.manual_seed(279)
    (prepare if p.phase=="prepare" else evaluate)(p.model,p.output)
if __name__=="__main__":main()
