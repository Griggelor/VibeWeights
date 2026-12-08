"""Use existing SocialPopulation experiential local heads with real heterogeneous prefixes.

A four-number typed contribution encodes presence/value for each of two ports.
This experiment tests participation/invitation, not general composition. The
request impulse is a shared lexical projection, not a task label or role ID.
"""
import argparse
import hashlib
import json
import random
from pathlib import Path
import torch
from safetensors.torch import load_file
from probe_native_fragment_coalition import BRIDGE,HEAD,SMOL,QWEN,LocalExpert,lexical_payload,operation_payload
from probe_cold_operation_qualification import direct_prefix,dump
from probe_cold_prefix_confirmation import direct_receiver_prefix,load_fit
from probe_cross_family_prefix_bridge import digest
from probe_real_language_baselines import sha_file,state_hash
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation
from vibeweights.fragment_multiport import pack_ports,unpack_ports
from vibeweights.environment import Signal

SMOL24="7cc39f25093c623163923df9361103949aafbdafae946c67b123b260c9dc43fe"
SMOL_HEAD="4e1ab523442e8570ea52b24f4dd5828acdcceccc4ecfc3e09354456c5dddbede"
MODES=("other","lexical","operation","combined")
TRAIN={
 "lexical":["Judge the sentiment in the statement.","Extract its original polarity.","Evaluate the valence of the statement itself.","Classify the base sentiment alone.","Assess the positivity of the statement.","Read the statement and return its sign.","Identify the lexical polarity before transformation.","Report the starting sentiment."],
 "operation":["Identify the directive category.","Classify the requested operation.","Determine the transformation type alone.","Report whether the operation reverses or preserves.","Read the instruction and return its sign.","Classify the requested change.","Determine the operation polarity.","Identify the transformation without applying it."],
 "combined":["Transform the sentiment by applying the directive.","Use the instruction on the statement to find the resulting sign.","Combine the original polarity and transformation.","Apply the operation to obtain the final sentiment.","Calculate the transformed sign of the statement.","Use both fields for the resulting polarity.","Determine the sentiment after the requested change.","Perform the directive on the lexical valence."],
 "other":["Extract the nouns from the statement.","Translate the document into Dutch.","Find the longest sentence.","Count the punctuation marks.","Identify the language used.","List the verbs in the passage.","Correct the spelling.","Summarize the document."]}
HELD={
 "lexical":["Give the polarity of the untransformed statement.","Evaluate just the original sentiment.","Classify the statement before any operation.","Report the lexical sign on its own."],
 "operation":["Give the class of the requested transformation.","Evaluate just the operation instruction.","Classify the directive as a standalone task.","Report the operation sign on its own."],
 "combined":["Apply the requested transformation to the base polarity.","Evaluate the final sentiment using the instruction.","Combine the directive and statement to derive the result.","Report the polarity after carrying out the operation."],
 "other":["Extract the adjectives in the passage.","Translate the document into Swedish.","Find the shortest word.","Count all the commas."]}
TRAIN_BASE=(("The parade was marvelous.",1),("I found the island delightful.",1),("The lecture was excellent.",1),("The garden seemed splendid.",1),("The journey was awful.",-1),("I found the arrangement revolting.",-1),("The meal was dreadful.",-1),("The production seemed atrocious.",-1))
TRAIN_OPS=(("Keep the original direction.",1),("Retain the sign without alteration.",1),("The inversion was rejected; preserve the setting.",1),("Reverse the original direction.",-1),("Replace the sign with its opposite.",-1),("The preservation was rejected; invert the setting.",-1),("No operation has been decided.",0),("Either keep or reverse the sign.",0),("Both options are permitted; neither is selected.",0))
HELD_BASE=(("The novel was magnificent.",1),("I found the itinerary charming.",1),("The design seemed wonderful.",1),("The reception was appalling.",-1),("I found the service miserable.",-1),("The presentation seemed horrendous.",-1))
HELD_OPS=(("Maintain the existing polarity.",1),("Leave the initial sign as it stands.",1),("Do not carry out the reversal; preserve the direction.",1),("Negate the existing polarity.",-1),("Take the opposite of the initial sign.",-1),("Do not carry out the preservation; reverse the direction.",-1),("Neither direction has been selected.",0),("The operation is left undecided.",0),("There is no requirement to preserve or invert.",0))
COHORT=digest([TRAIN,HELD,TRAIN_BASE,TRAIN_OPS,HELD_BASE,HELD_OPS])
assert len(set(sum(TRAIN.values(),[])+sum(HELD.values(),[])))==48

def impulse(tok,request):
    # Common deterministic lexical projection; no local head/identity feature.
    ids=tok(request,add_special_tokens=False)["input_ids"]
    z=torch.zeros(64,dtype=torch.float32)
    for i in ids:
        h=hashlib.sha256(str(i).encode()).digest()
        z[int.from_bytes(h[:4],"little")%64]+=1 if h[4]&1 else -1
    norm=float(z.norm())
    if not norm:raise RuntimeError("empty impulse")
    return tuple((z/norm).tolist())

class PrefixPort:
    output_width=4
    def __init__(self,id,prefix,head,kind,port,identity,bridge=None,memo=False):
        self.id=id;self.port=port;self.kind=kind
        self.artifact_sha256=digest(["heterogeneous-social-prefix-port-v1",identity,kind,port])
        self.local=LocalExpert(id,prefix,head,kind,bridge)
        self.memo={} if memo else None
        self.calls=0;self.forwards=0
    def contribute(self,payload):
        values=unpack_ports(payload,3)[self.port]
        self.calls+=1
        if self.memo is not None and values in self.memo:return self.memo[values]
        v=self.local.forward((Signal("global",self.kind+":tokens",values),))[0].values[0]
        self.forwards+=1
        result=(1.,float(v),0.,0.) if self.kind=="lexical" else (0.,0.,1.,float(v))
        if self.memo is not None:self.memo[values]=result
        return result

def material(bridge,head,smol_head,memo):
    if (sha_file(bridge),sha_file(head),sha_file(smol_head))!=(BRIDGE,HEAD,SMOL_HEAD):
        raise RuntimeError("head artifact pin mismatch")
    bh=load_file(str(bridge));qh=load_file(str(head));sh=load_file(str(smol_head))
    sm,st,_=direct_receiver_prefix("smol",SMOL)
    q,qt=direct_prefix("qwen",QWEN)
    so,sot=direct_prefix("smol",SMOL24)
    cores=[
        PrefixPort("peer-a",sm,load_fit(bh,"donor_head"),"lexical",0,[SMOL,BRIDGE,"paired"],load_fit(bh,"paired"),memo),
        PrefixPort("peer-b",q,load_fit(qh,"operation"),"operation",1,[QWEN,HEAD,"operation"],memo=memo),
        PrefixPort("peer-c",sm,load_fit(bh,"receiver_head"),"lexical",0,[SMOL,BRIDGE,"receiver_head"],memo=memo),
        PrefixPort("peer-d",so,load_fit(sh,"operation"),"operation",2,[SMOL24,SMOL_HEAD,"operation"],memo=memo)]
    return cores,(st,qt,sot),((sm,SMOL),(q,QWEN),(so,SMOL24))

def case(tok,request,mode,base,operation):
    st,qt,sot=tok
    b,y=base;o,v=operation
    payload=pack_ports([lexical_payload(st,b),operation_payload(qt,o),operation_payload(sot,o)])
    target={"other":(0.,0.,0.,0.),"lexical":(1.,float(y),0.,0.),
            "operation":(0.,0.,1.,float(v)),"combined":(1.,float(y),1.,float(v))}[mode]
    def oracle(candidate):
        error=sum(abs(a-b) for a,b in zip(candidate,target))
        return candidate==target,max(-1.,1.-error/4.)
    return impulse(st,request),payload,target,oracle

def head_hash(store):
    return digest(store.db.execute("SELECT session,owner,peer,revision,sha FROM social_heads_v1 ORDER BY session,owner,peer,revision").fetchall())

def pop(store,cores):
    return SocialPopulation(store,cores,width=64,credit_policy="isolated-activation-v2",self_credit_policy="directional-v1")

def totals(cores):
    return {"core_calls":sum(c.calls for c in cores),"native_forwards":sum(c.forwards for c in cores)}

def prepare(bridge,head,smol_head,out):
    out.mkdir(parents=True,exist_ok=False)
    cores,tok,pins=material(bridge,head,smol_head,True)
    store=Cooperation(out/"social.sqlite")
    try:
        p=pop(store,cores);rng=random.Random(265);rows=[]
        schedule=[(m,r) for m in MODES for r in TRAIN[m]]*12
        rng.shuffle(schedule)
        for i,(mode,request) in enumerate(schedule):
            z,payload,target,oracle=case(tok,request,mode,TRAIN_BASE[rng.randrange(8)],TRAIN_OPS[rng.randrange(9)])
            seed=rng.randrange(2**63)
            for session,learn in (("plastic",True),("frozen",False)):
                receipt=p.run(session,f"train-{i}",z,payload,oracle,oracle_id="typed-port-utility-v1",
                    shots=2,seed=seed,learn=learn,proposal_policy="exact-alternatives-v1",
                    peer_credit_policy="verified-redundant-cost-v1",shot_recall=True)
                rows.append({"episode":i,"mode":mode,"session":session,"verified":receipt["verified"],
                             "core_calls":receipt["core_calls"],"updates":len(receipt["updates"])})
        heads=head_hash(store);quick=store.db.execute("PRAGMA quick_check").fetchone()[0]
    finally:store.close()
    if not all(state_hash(p)==h for p,h in pins) or quick!="ok":raise RuntimeError("training integrity")
    dump(out/"prepare.json",{"cohort":COHORT,"database_sha256":sha_file(out/"social.sqlite"),"head_hash":heads,
         "training_episodes_per_arm":len(schedule),"training":rows,"training_work":totals(cores),
         "memo_training_only":True,"held_encoded_during_prepare":False,"prefixes_unchanged":True})

def evaluate(bridge,head,smol_head,out):
    prep=json.loads((out/"prepare.json").read_text())
    if prep["cohort"]!=COHORT or prep["database_sha256"]!=sha_file(out/"social.sqlite"):raise RuntimeError("cold training database pin")
    cores,tok,pins=material(bridge,head,smol_head,False)
    store=Cooperation(out/"social.sqlite")
    try:
        p=pop(store,cores)
        if head_hash(store)!=prep["head_hash"]:raise RuntimeError("cold head hash")
        rows=[];rng=random.Random(26501)
        arms=("plastic","no_recall","frozen","frozen_shots","all_active")
        for mode in MODES:
            for i,request in enumerate(HELD[mode]):
                for j in range(3):
                    base=HELD_BASE[(i+j*2)%6];operation=HELD_OPS[(i*3+j)%9]
                    z,payload,target,oracle=case(tok,request,mode,base,operation)
                    seed=rng.randrange(2**63);result={}
                    for arm in arms:
                        session="plastic" if arm in ("plastic","no_recall") else "frozen"
                        receipt=p.run(session,f"held-{mode}-{i}-{j}-{arm}",z,payload,oracle,oracle_id="typed-port-utility-v1",
                            learn=False,recall=arm!="no_recall",all_active=arm=="all_active",
                            shots=2 if arm=="frozen_shots" else 0,seed=seed,
                            proposal_policy="exact-alternatives-v1",peer_credit_policy="verified-redundant-cost-v1")
                        if receipt["updates"]:raise RuntimeError("held head update")
                        result[arm]={k:receipt[k] for k in ("verified","candidate","members","self_activated","events","core_calls","evaluated_members")}
                    rows.append({"mode":mode,"request":request,"base":base,"operation":operation,"target":target,"arms":result})
        counts={a:{m:sum(r["arms"][a]["verified"] for r in rows if r["mode"]==m) for m in MODES} for a in arms}
        calls={a:sum(r["arms"][a]["core_calls"] for r in rows) for a in arms}
        invitations={a:sum(e["kind"]=="INVITE" for r in rows for e in r["arms"][a]["events"]) for a in arms}
        learned=sum(counts["plastic"].values());frozen=sum(counts["frozen"].values())
        unchanged=head_hash(store)==prep["head_hash"] and all(state_hash(p)==h for p,h in pins)
        quick=store.db.execute("PRAGMA quick_check").fetchone()[0]
        work=totals(cores)
        if work["native_forwards"]!=sum(calls.values()) or work["core_calls"]!=sum(calls.values()):
            raise RuntimeError("held actual work mismatch")
        gate=unchanged and quick=="ok" and learned>=40 and all(counts["plastic"][m]>=9 for m in MODES) and counts["plastic"]["other"]==12 and learned>=frozen+12 and calls["plastic"]<=96 and invitations["plastic"]>0
        dump(out/"report.json",{"contract":"dev265-heterogeneous-social-experience-v1","cohort":COHORT,
            "rows":rows,"counts":counts,"actual_prefix_calls":calls,"invitations":invitations,
            "held_work":work,"head_and_prefixes_unchanged":unchanged,"sqlite_quick_check":quick,
            "bounded_gate":gate,"full_assimilation_pass":False,"emergent_group_pass":False,"promotion":False})
    finally:store.close()

def main():
    p=argparse.ArgumentParser()
    for name in ("bridge","head","smol-head","output"):p.add_argument("--"+name,type=Path,required=True)
    p.add_argument("--phase",choices=("prepare","evaluate"),required=True);a=p.parse_args()
    torch.set_num_threads(2);torch.manual_seed(265)
    (prepare if a.phase=="prepare" else evaluate)(a.bridge,a.head,a.smol_head,a.output)
if __name__=="__main__":main()
