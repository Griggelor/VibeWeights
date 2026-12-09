"""Matched fresh real-prefix experiment: coordinated versus prior peer credit."""
import argparse
import json
import random
from pathlib import Path
import torch
from probe_heterogeneous_social_experience import material,case,head_hash,pop,totals,MODES
from probe_cross_family_prefix_bridge import digest
from probe_real_language_baselines import sha_file,state_hash
from probe_cold_operation_qualification import dump
from vibeweights.coalition import Cooperation
from vibeweights.social_peer_credit import POLICY

LEGACY="verified-redundant-cost-v1"
TRAIN={
 "lexical":["Evaluate the opinion expressed by the statement.","Extract the sentiment prior to any changes.",
 "Decide whether the stated opinion is favorable.","Report the starting polarity alone.",
 "Classify the appraisal without executing the instruction.","Identify the sentiment of the original text.",
 "Assess the statement on its own merits.","Return the sign of the initial evaluation."],
 "operation":["Evaluate the instruction independently.","Extract the operation class from the directive.",
 "Decide whether the requested sign change is a reversal.","Report the operation category alone.",
 "Classify the modification without evaluating the opinion.","Identify the intended sign transformation.",
 "Assess the instruction on its own merits.","Return the direction of the requested operation."],
 "combined":["Evaluate the opinion after the requested modification.","Apply the directive and return the resulting polarity.",
 "Derive the resulting sign from both the statement and instruction.","Combine the original appraisal with the requested operation.",
 "Classify the transformed opinion.","Identify the polarity that results from executing the directive.",
 "Assess the modified sentiment after the operation.","Return the sign obtained by transforming the initial evaluation."],
 "other":["Extract the proper names in the passage.","Translate the passage into Portuguese.",
 "Count the occurrences of the letter e.","Find the longest adjective.","Correct the punctuation.",
 "Describe the document layout.","List the conjunctions.","Rewrite the text in past tense."]}
HELD={
 "lexical":["Assess the original opinion, without carrying out any change.",
 "Return only the polarity expressed by the source statement.",
 "Read the evaluation and classify its sentiment before modification.",
 "Determine the sign of the appraisal independently of the instruction."],
 "operation":["Assess the requested change, without evaluating the opinion.",
 "Return only the category of the directive.",
 "Read the operation and classify its direction without executing it.",
 "Determine the transformation type independently of the statement."],
 "combined":["Assess the opinion as modified by the directive.",
 "Return the polarity that follows from applying the requested change.",
 "Use the statement and instruction to compute the transformed sentiment.",
 "Determine the sign after executing the operation on the appraisal."],
 "other":["Extract the prepositions in the passage.","Translate the passage into Norwegian.",
 "Count the occurrences of the letter a.","Rewrite the text in future tense."]}
TRAIN_BASE=(("The festival was brilliant.",1),("I considered the scenery exquisite.",1),
 ("The museum seemed excellent.",1),("The visit was splendid.",1),
 ("The transport was horrid.",-1),("I considered the arrangement ghastly.",-1),
 ("The show seemed atrocious.",-1),("The stay was miserable.",-1))
TRAIN_OPS=(("Keep the initial polarity intact.",1),("Retain the sign in its existing form.",1),
 ("The proposed reversal was canceled; maintain the setting.",1),
 ("Invert the initial polarity.",-1),("Replace the current sign by its opposite.",-1),
 ("The proposed preservation was canceled; reverse the setting.",-1),
 ("No transformation has been chosen.",0),("Either retain or invert the polarity.",0),
 ("Both choices are authorized but none is required.",0))
HELD_BASE=(("The recital was sublime.",1),("I found the excursion enchanting.",1),
 ("The landscape seemed spectacular.",1),("The accommodation was repulsive.",-1),
 ("I found the dinner disappointing.",-1),("The display seemed abysmal.",-1))
HELD_OPS=(("Conserve the current sign.",1),("Keep the existing polarity unchanged.",1),
 ("Reject the proposed inversion; retain the direction.",1),
 ("Negate the current sign.",-1),("Use the contrary direction to the original.",-1),
 ("Reject the proposed retention; invert the direction.",-1),
 ("There is no chosen transformation.",0),("The choice of operation remains open.",0),
 ("Both reversal and retention are allowed, with neither mandatory.",0))
COHORT=digest([TRAIN,HELD,TRAIN_BASE,TRAIN_OPS,HELD_BASE,HELD_OPS])
assert len(set(sum(TRAIN.values(),[])+sum(HELD.values(),[])))==48

def prepare(bridge,head,smol_head,out):
    out.mkdir(parents=True,exist_ok=False)
    cores,tok,pins=material(bridge,head,smol_head,True)
    store=Cooperation(out/"social.sqlite")
    try:
        p=pop(store,cores);rng=random.Random(268);rows=[]
        schedule=[(m,r) for m in MODES for r in TRAIN[m]]*12
        rng.shuffle(schedule)
        for i,(mode,request) in enumerate(schedule):
            z,payload,target,oracle=case(tok,request,mode,TRAIN_BASE[rng.randrange(8)],TRAIN_OPS[rng.randrange(9)])
            seed=rng.randrange(2**63)
            for session,policy,learn in (("coordinated",POLICY,True),("legacy",LEGACY,True),("frozen",LEGACY,False)):
                receipt=p.run(session,f"train-{i}",z,payload,oracle,oracle_id="typed-port-utility-v1",
                    shots=2,seed=seed,learn=learn,proposal_policy="exact-alternatives-v1",
                    peer_credit_policy=policy,shot_recall=True)
                evidence=receipt.get("coordinated_peer_credit",{})
                rows.append({"episode":i,"mode":mode,"session":session,"verified":receipt["verified"],
                             "core_calls":receipt["core_calls"],"oracle_calls":receipt["oracle_calls"],
                             "updates":len(receipt["updates"]),"peer_evidence":evidence.get("edges",[])})
        heads=head_hash(store);quick=store.db.execute("PRAGMA quick_check").fetchone()[0]
    finally:store.close()
    if not all(state_hash(p)==h for p,h in pins) or quick!="ok":raise RuntimeError("training integrity")
    dump(out/"prepare.json",{"cohort":COHORT,"database_sha256":sha_file(out/"social.sqlite"),"head_hash":heads,
         "training_episodes_per_arm":len(schedule),"training":rows,"training_work":totals(cores),
         "memo_training_only":True,"held_encoded_during_prepare":False,"prefixes_unchanged":True})

def evaluate(bridge,head,smol_head,out):
    prep=json.loads((out/"prepare.json").read_text())
    if prep["cohort"]!=COHORT or prep["database_sha256"]!=sha_file(out/"social.sqlite"):raise RuntimeError("cold database pin")
    cores,tok,pins=material(bridge,head,smol_head,False)
    store=Cooperation(out/"social.sqlite")
    try:
        p=pop(store,cores)
        if head_hash(store)!=prep["head_hash"]:raise RuntimeError("cold head hash")
        rows=[];rng=random.Random(26801)
        arms=("coordinated","coordinated_no_recall","legacy","legacy_no_recall","frozen","all_active")
        for mode in MODES:
            for i,request in enumerate(HELD[mode]):
                for j in range(3):
                    base=HELD_BASE[(i+j*2)%6];operation=HELD_OPS[(i*3+j)%9]
                    z,payload,target,oracle=case(tok,request,mode,base,operation)
                    seed=rng.randrange(2**63);result={}
                    for arm in arms:
                        session="coordinated" if arm.startswith("coordinated") else "legacy" if arm.startswith("legacy") else "frozen"
                        receipt=p.run(session,f"held-{mode}-{i}-{j}-{arm}",z,payload,oracle,oracle_id="typed-port-utility-v1",
                            learn=False,recall=not arm.endswith("no_recall"),all_active=arm=="all_active",
                            seed=seed,proposal_policy="exact-alternatives-v1",
                            peer_credit_policy=POLICY if session=="coordinated" else LEGACY)
                        if receipt["updates"] or "coordinated_peer_credit" in receipt:raise RuntimeError("held head update/evidence")
                        result[arm]={k:receipt[k] for k in ("verified","candidate","members","self_activated","events","core_calls","evaluated_members","oracle_calls")}
                    rows.append({"mode":mode,"request":request,"base":base,"operation":operation,"target":target,"arms":result})
        counts={a:{m:sum(r["arms"][a]["verified"] for r in rows if r["mode"]==m) for m in MODES} for a in arms}
        calls={a:sum(r["arms"][a]["core_calls"] for r in rows) for a in arms}
        invitations={a:sum(e["kind"]=="INVITE" for r in rows for e in r["arms"][a]["events"]) for a in arms}
        unchanged=head_hash(store)==prep["head_hash"] and all(state_hash(p)==h for p,h in pins)
        quick=store.db.execute("PRAGMA quick_check").fetchone()[0]
        work=totals(cores)
        if work["native_forwards"]!=sum(calls.values()) or work["core_calls"]!=sum(calls.values()):
            raise RuntimeError("held actual work mismatch")
        scores={a:sum(c.values()) for a,c in counts.items()}
        gate=unchanged and quick=="ok" and scores["coordinated"]>=40 and all(counts["coordinated"][m]>=9 for m in MODES) and counts["coordinated"]["other"]==12 and scores["coordinated"]>=scores["legacy"]+6 and scores["coordinated"]>=scores["coordinated_no_recall"] and calls["coordinated"]<=96 and invitations["coordinated"]>0
        dump(out/"report.json",{"contract":"dev268-peer-credit-comparison-v1","cohort":COHORT,
            "rows":rows,"counts":counts,"scores":scores,"actual_prefix_calls":calls,"invitations":invitations,
            "held_work":work,"head_and_prefixes_unchanged":unchanged,"sqlite_quick_check":quick,
            "bounded_gate":gate,"full_assimilation_pass":False,"emergent_group_pass":False,"promotion":False})
    finally:store.close()

def main():
    p=argparse.ArgumentParser()
    for name in ("bridge","head","smol-head","output"):p.add_argument("--"+name,type=Path,required=True)
    p.add_argument("--phase",choices=("prepare","evaluate"),required=True);a=p.parse_args()
    torch.set_num_threads(2);torch.manual_seed(268)
    (prepare if a.phase=="prepare" else evaluate)(a.bridge,a.head,a.smol_head,a.output)
if __name__=="__main__":main()
