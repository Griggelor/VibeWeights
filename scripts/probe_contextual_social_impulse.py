"""Matched contextual versus lexical request perception, no host selection labels.

A frozen Qwen12 prefix provides a broadcast latent impulse. The unsupervised
projection fits only a training-request mean; SocialPopulation retains local
activation and invitation learning. No contextual head supplies task classes.
"""
import argparse
import json
import random
from pathlib import Path
import torch
from safetensors.torch import save_file,load_file
from probe_heterogeneous_social_experience import material,case,head_hash,pop,totals,MODES
from probe_cold_operation_qualification import features,dump
from probe_cross_family_prefix_bridge import digest
from probe_real_language_baselines import sha_file,state_hash
from vibeweights.coalition import Cooperation

POLICY="verified-redundant-cost-v1"
TRAIN={m:[] for m in MODES}
HELD={m:[] for m in MODES}
for a,b in (("appraisal","directive"),("opinion","operation"),("source valence","instruction"),("evaluation","transformation")):
    for frame in ("Return {a}; do not process {b}.","Focus exclusively on {a}, leaving {b} aside.",
                  "Give the class of {a} independently of {b}.","Select {a} and disregard {b}."):
        TRAIN["lexical"].append(frame.format(a=a,b=b));TRAIN["operation"].append(frame.format(a=b,b=a))
    for frame in ("Carry out {b} on {a} to obtain the final sign.","Derive the resulting polarity using {a} and {b}.",
                  "Calculate the modified {a} in accordance with {b}.","Produce the final sign by transforming {a} according to {b}."):
        TRAIN["combined"].append(frame.format(a=a,b=b))
    for frame in ("Translate {a} and {b} into Finnish.","Find the longest noun in {a} and {b}.",
                  "Count all spaces in {a} and {b}.","Proofread {a} and {b} for typos."):
        TRAIN["other"].append(frame.format(a=a,b=b))
for a,b in (("opinion","directive"),("source valence","operation")):
    for frame in ("Prioritize {a} rather than {b}.","Leave {b} untouched and classify {a}."):
        HELD["lexical"].append(frame.format(a=a,b=b));HELD["operation"].append(frame.format(a=b,b=a))
    for frame in ("Use {b} on {a} and state the resulting polarity.","Determine the transformed sign of {a} by following {b}."):
        HELD["combined"].append(frame.format(a=a,b=b))
    for frame in ("Find the shortest noun in {a} and {b}.","Translate {a} and {b} into Danish."):
        HELD["other"].append(frame.format(a=a,b=b))
TRAIN_BASE=(("The ceremony was superb.",1),("I considered the scenery captivating.",1),
 ("The performance seemed exquisite.",1),("The outing was terrific.",1),
 ("The delay was intolerable.",-1),("I considered the service lamentable.",-1),
 ("The exhibit seemed pitiful.",-1),("The voyage was wretched.",-1))
TRAIN_OPS=(("Preserve the polarity now in effect.",1),("Leave the sign unaltered.",1),
 ("Decline the reversal request; keep the direction.",1),
 ("Invert the polarity now in effect.",-1),("Substitute the opposite sign.",-1),
 ("Decline the preservation request; reverse the direction.",-1),
 ("The choice of transformation has been deferred.",0),("Either retain or negate the sign.",0),
 ("Both transformations are permitted and neither is specified.",0))
HELD_BASE=(("The exhibition was glorious.",1),("I found the architecture delightful.",1),
 ("The arrangement seemed exceptional.",1),("The waiting time was unbearable.",-1),
 ("I found the reception unsatisfactory.",-1),("The performance seemed dismal.",-1))
HELD_OPS=(("Keep the polarity as presently defined.",1),("Retain the sign without modifying it.",1),
 ("Withdraw the request to invert; maintain the direction.",1),
 ("Set the polarity to its inverse.",-1),("Use the contrary sign instead of the current sign.",-1),
 ("Withdraw the request to retain; reverse the direction.",-1),
 ("A transformation has not yet been authorized.",0),("No operation has been selected for the sign.",0),
 ("Retention and reversal are both optional.",0))
COHORT=digest([TRAIN,HELD,TRAIN_BASE,TRAIN_OPS,HELD_BASE,HELD_OPS])
assert all(len(TRAIN[m])==16 and len(HELD[m])==4 for m in MODES)
assert len(set(sum(TRAIN.values(),[])+sum(HELD.values(),[])))==80

def project(v,mean,matrix):
    z=(v.double()-mean)@matrix
    norm=float(z.norm())
    if not torch.isfinite(z).all() or norm<=1e-12:raise RuntimeError("invalid contextual impulse")
    # Keep norm inside the existing ABI tolerance after FP32 conversion.
    return tuple((z/norm).float().tolist())

def prepare(bridge,head,smol_head,out):
    out.mkdir(parents=True,exist_ok=False)
    cores,tok,pins=material(bridge,head,smol_head,True)
    qwen=pins[1][0];qt=tok[1]
    texts=[r for m in MODES for r in TRAIN[m]]
    vectors=features(qwen,qt,texts).double()
    mean=vectors.mean(0)
    matrix=torch.randn((vectors.shape[1],64),generator=torch.Generator().manual_seed(269),dtype=torch.float64)/(64**.5)
    save_file({"mean":mean.contiguous(),"matrix":matrix.contiguous()},str(out/"projection.safetensors"))
    contexts={r:project(v,mean,matrix) for r,v in zip(texts,vectors)}
    store=Cooperation(out/"social.sqlite")
    try:
        p=pop(store,cores);rng=random.Random(269);rows=[]
        schedule=[(m,r) for m in MODES for r in TRAIN[m]]*6
        rng.shuffle(schedule)
        for i,(mode,request) in enumerate(schedule):
            z,payload,target,oracle=case(tok,request,mode,TRAIN_BASE[rng.randrange(8)],TRAIN_OPS[rng.randrange(9)])
            seed=rng.randrange(2**63)
            for session,learn in (("context",True),("bag",True),("frozen",False)):
                receipt=p.run(session,f"train-{i}",contexts[request] if session=="context" else z,payload,oracle,
                    oracle_id="typed-port-utility-v1",shots=2,seed=seed,learn=learn,
                    proposal_policy="exact-alternatives-v1",peer_credit_policy=POLICY,shot_recall=True)
                rows.append({"episode":i,"mode":mode,"session":session,"verified":receipt["verified"],
                             "core_calls":receipt["core_calls"],"oracle_calls":receipt["oracle_calls"],
                             "updates":len(receipt["updates"])})
        heads=head_hash(store);quick=store.db.execute("PRAGMA quick_check").fetchone()[0]
    finally:store.close()
    if not all(state_hash(p)==h for p,h in pins) or quick!="ok":raise RuntimeError("training integrity")
    dump(out/"prepare.json",{"cohort":COHORT,"database_sha256":sha_file(out/"social.sqlite"),"head_hash":heads,
         "projection_sha256":sha_file(out/"projection.safetensors"),"training_episodes_per_arm":len(schedule),
         "training":rows,"training_work":totals(cores),"training_context_text_encodings":len(texts),
         "training_context_batch_forwards":(len(texts)+7)//8,
         "memo_training_only":True,"held_encoded_during_prepare":False,"prefixes_unchanged":True})

def evaluate(bridge,head,smol_head,out):
    prep=json.loads((out/"prepare.json").read_text())
    if prep["cohort"]!=COHORT or prep["database_sha256"]!=sha_file(out/"social.sqlite") or prep["projection_sha256"]!=sha_file(out/"projection.safetensors"):
        raise RuntimeError("cold identity mismatch")
    projection=load_file(str(out/"projection.safetensors"))
    mean,matrix=projection["mean"],projection["matrix"]
    cores,tok,pins=material(bridge,head,smol_head,False)
    qwen=pins[1][0];qt=tok[1]
    store=Cooperation(out/"social.sqlite")
    try:
        p=pop(store,cores)
        if head_hash(store)!=prep["head_hash"]:raise RuntimeError("cold head hash")
        rows=[];rng=random.Random(26901)
        arms=("context","context_no_recall","bag","bag_no_recall","frozen","all_active")
        for mode in MODES:
            for i,request in enumerate(HELD[mode]):
                for j in range(3):
                    base=HELD_BASE[(i+j*2)%6];operation=HELD_OPS[(i*3+j)%9]
                    z,payload,target,oracle=case(tok,request,mode,base,operation)
                    seed=rng.randrange(2**63);result={}
                    for arm in arms:
                        session="context" if arm.startswith("context") else "bag" if arm.startswith("bag") else "frozen"
                        contextual=session=="context"
                        # Actual request prefix forward for each contextual arm,
                        # each episode, with no memo or shared held latent.
                        impulse=project(features(qwen,qt,[request])[0],mean,matrix) if contextual else z
                        receipt=p.run(session,f"held-{mode}-{i}-{j}-{arm}",impulse,payload,oracle,oracle_id="typed-port-utility-v1",
                            learn=False,recall=not arm.endswith("no_recall"),all_active=arm=="all_active",
                            seed=seed,proposal_policy="exact-alternatives-v1",peer_credit_policy=POLICY)
                        if receipt["updates"]:raise RuntimeError("held head update")
                        result[arm]={k:receipt[k] for k in ("verified","candidate","members","self_activated","events","core_calls","evaluated_members","oracle_calls")}
                        result[arm]["request_prefix_calls"]=int(contextual)
                        result[arm]["impulse"]=list(impulse)
                    rows.append({"mode":mode,"request":request,"base":base,"operation":operation,"target":target,"arms":result})
        counts={a:{m:sum(r["arms"][a]["verified"] for r in rows if r["mode"]==m) for m in MODES} for a in arms}
        calls={a:sum(r["arms"][a]["core_calls"] for r in rows) for a in arms}
        request_calls={a:sum(r["arms"][a]["request_prefix_calls"] for r in rows) for a in arms}
        invitations={a:sum(e["kind"]=="INVITE" for r in rows for e in r["arms"][a]["events"]) for a in arms}
        unchanged=head_hash(store)==prep["head_hash"] and all(state_hash(p)==h for p,h in pins)
        quick=store.db.execute("PRAGMA quick_check").fetchone()[0]
        work=totals(cores)
        if work["native_forwards"]!=sum(calls.values()) or work["core_calls"]!=sum(calls.values()):
            raise RuntimeError("held competence work mismatch")
        scores={a:sum(c.values()) for a,c in counts.items()}
        gate=unchanged and quick=="ok" and scores["context"]>=40 and all(counts["context"][m]>=9 for m in MODES) and counts["context"]["other"]==12 and scores["context"]>=scores["bag"]+6 and scores["context"]>=scores["context_no_recall"] and calls["context"]<=96 and calls["context"]+request_calls["context"]<=144 and invitations["context"]>0
        dump(out/"report.json",{"contract":"dev269-contextual-social-impulse-v1","cohort":COHORT,
            "rows":rows,"counts":counts,"scores":scores,"actual_competence_prefix_calls":calls,
            "actual_request_prefix_calls":request_calls,"invitations":invitations,
            "held_work":work,"head_and_prefixes_unchanged":unchanged,"sqlite_quick_check":quick,
            "bounded_gate":gate,"full_assimilation_pass":False,"emergent_group_pass":False,"promotion":False})
    finally:store.close()

def main():
    p=argparse.ArgumentParser()
    for name in ("bridge","head","smol-head","output"):p.add_argument("--"+name,type=Path,required=True)
    p.add_argument("--phase",choices=("prepare","evaluate"),required=True);a=p.parse_args()
    torch.set_num_threads(2);torch.manual_seed(269)
    (prepare if a.phase=="prepare" else evaluate)(a.bridge,a.head,a.smol_head,a.output)
if __name__=="__main__":main()
