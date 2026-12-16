"""New deterministic reference on exact original public practice observations.
No legacy replay waiver, no held scores, no private withheld proposal inspection.
"""
import argparse,hashlib,json,math,sqlite3,tempfile,time,zipfile
from pathlib import Path
from contextlib import closing
import torch
from vibeweights.dialogue_learning import pin,require
from vibeweights.qwen3_fragments import _hash
from vibeweights.social_native_communication import feature,CONTRACT
from vibeweights.social_canonical_ridge_reference import fit,score,POLICY
from cohort_joint_publication_fit_control import WORLDS,OWNERS,cohort
from audit_publication_score_geometry import PINS

REPORTS={"dotted":"c9f9530d531fb765f328df7dbb36aa7a453285ae079f7914a9f1be57444a8a4f",
         "ribbed":"c32edd76810491dd969ef5e12615da646098dbd075f731feb7e49549afe3318c"}
def sha(b):return hashlib.sha256(b).hexdigest()
def dump(p,r):p.write_bytes((json.dumps(r,sort_keys=True,indent=2,allow_nan=False)+"\n").encode("utf-8"))

def inspect(path,world,fit_operator=fit):
    raw=path.read_bytes()
    require(len(raw)<=128*1024**2 and sha(raw)==PINS[world],"exact original ZIP")
    with zipfile.ZipFile(path) as z,tempfile.TemporaryDirectory() as td:
        require(set(z.namelist())=={"report.json","cold.json","sgd.sqlite","stratified.sqlite"}
                and len(z.namelist())==4 and sum(x.file_size for x in z.infolist())<=128*1024**2
                and z.testzip() is None,"exact original archive coverage")
        rb=z.read("report.json");r=json.loads(rb);c=json.loads(z.read("cold.json"))
        require(sha(rb)==REPORTS[world] and c["report_sha256"]==REPORTS[world]
                and c["cold_exact"] and r["status"]=="COMPLETED" and r["pattern"]==world
                and r["cohort"]==cohort(world) and r["admission"] is False
                and r["held_heads_frozen"] is True,"exact original report/cold identity")
        a=r["arms"]["stratified"];dbpath=Path(td)/"original.sqlite"
        journal=z.read("stratified.sqlite");dbpath.write_bytes(journal)
        obs={o:[] for o in OWNERS};prior={o:"" for o in OWNERS};material=[];details=[]
        with closing(sqlite3.connect(dbpath.resolve().as_uri()+"?mode=ro",uri=True)) as db:
            require(db.execute("PRAGMA quick_check").fetchall()==[("ok",)],"intact original journal")
            for q,row in zip(cohort(world)["practice"],a["practice"],strict=True):
                x=row["receipt"];ep=q["id"]
                original=db.execute("SELECT receipt,receipt_sha FROM social_episodes_v1 WHERE session=? AND episode=?",(x["session"],ep)).fetchone()
                require(original is not None,"exact original public practice receipt")
                y=json.loads(original[0]);require(_hash(y)==original[1] and x=={**y,"historical":False},"original journal receipt identity")
                nt=y["native_text"];comm=nt["communication"]
                require(nt["public_learning_resolution"]["effective_learning"],"actual practice learning")
                for u in comm["updates"]:
                    o=u["owner"];target=u["target"]
                    require(o in OWNERS and o in comm["published"] and o in nt["exchange"]["initial"]
                            and target in (-1.,1.) and target==comm["evidence"][o]["target"],
                            "actual public observation only")
                    proposal=nt["exchange"]["initial"][o]
                    f=feature(y["impulse"],proposal).tolist()
                    require(pin(f)==comm["decisions"][o]["feature_sha256"] and pin(proposal)==comm["decisions"][o]["proposal_sha256"],
                            "exact original public feature identity")
                    rev=len(obs[o])+1
                    h=db.execute("SELECT episode,previous,weights,sha FROM social_communication_heads_v1 WHERE session=? AND owner=? AND revision=?",
                        (x["session"],o,rev)).fetchone()
                    require(h is not None and h[0]==ep and h[1]==prior[o] and u["revision"]==rev,"exact original ancestry")
                    old=json.loads(h[2])
                    require(h[3]==u["sha256"]==pin([CONTRACT,x["session"],o,rev,ep,prior[o],old]),"exact stored original weight identity")
                    start=time.monotonic();w,rec=fit_operator((f,target),obs[o]);elapsed=time.monotonic()-start
                    require(rec["sign_counts"]==u["fit"]["sign_counts"] and rec["observations"]==u["fit"]["observations"],
                            "same actual observed sign strata")
                    delta=[b-v for v,b in zip(old,w,strict=True)]
                    n=math.sqrt(math.fsum(v*v for v in old))
                    e=math.sqrt(math.fsum(v*v for v in delta))
                    candidate=dict(world=world,episode=ep,owner=o,revision=rev,feature_sha256=pin(f),
                        receipt=rec,practice_score=score(w,f))
                    material.append(candidate)
                    details.append(dict(**candidate,old_weight_sha256=pin(old),exact_same_legacy_weights=old==w,
                        numeric_difference_count=sum(v!=b for v,b in zip(old,w,strict=True)),
                        max_absolute_difference=max(map(abs,delta)),relative_l2=e/n if n else None,
                        canonical_seconds=elapsed))
                    obs[o].insert(0,(f,target));prior[o]=h[3]
            require(all(len(obs[o])==2 and prior[o]==a["heads_before_held"]["publication"][o]["sha256"]
                        for o in OWNERS),"complete actual public histories")
        require(dbpath.read_bytes()==journal,"unchanged original journal")
    return material,details

if __name__=="__main__":
    torch.set_num_threads(2);torch.set_num_interop_threads(1)
    p=argparse.ArgumentParser()
    for k in WORLDS:p.add_argument("--"+k,type=Path,required=True)
    p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=False)
    m=[];d=[]
    for k in WORLDS:
        x,y=inspect(getattr(a,k),k);m.extend(x);d.extend(y)
    require(len(m)==8,"complete eight original public practice transitions")
    require(pin(m)=="628559873f2b25bf5aa28e3a5f9051fa90d9cd928ae4e13876b017a93cf0a0e2","exact prior cross-platform canonical material identity")
    dump(a.output/"material.json",dict(contract=POLICY,canonical_receipts=m,material_sha256=pin(m),admission=False))
    dump(a.output/"review.json",dict(contract=POLICY,original_zip_pins=PINS,details=d,
        held_scores_used=False,legacy_replay_waived=False,legacy_weights_replaced=False,
        historical_source_qualified=False,private_withheld_text_assessed=False,admission=False))
