"""Read-only, artifact-bound seventh-owner snapshot plan.

This is NOT a full application replay or executable population grant.
Rebuild actual current social heads from admission and all68 measured SGD
records. Never write the original database or admit a peer.
"""
import argparse,hashlib,json,math,sqlite3,tempfile,zipfile
from pathlib import Path
import torch
from vibeweights.factory import digest
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.social_serial import require
from vibeweights.serial_temporal_readout import TemporalCandidate,HEAD,STEPS

REVISION_ZIP="2aee01c6f92a895d0f6fa3859b11d5d4d416d53b7e7a1e4dda73fc15a6706430"
MATERIAL_ZIP="00e26f8cd5ff1d64685b9fb4db747bc9d5d3d6142f37cbd9405485c890f7a409"
REVISION="05802a6f8d0a7464641dd7814e0a5e5bfbcbe16697633dc95adc4ddd5e1b79d6"
FINAL="2b1ec33190781e78976c897af8bb8826c8182f22108c3baeefda1734b9c541a0"
HEAD_PIN="617466b0f827b4c6660794c9d92fc132e5efba1d9a828613329ba0e8073098d5"
ADMISSION="049fb96a8e2b1639c2d9120cf8cd2692bad6e02b3baeae5ffaed3c53949cc5a5"
QUALIFICATION="24996b23b5d56e5c2e5d7cd91d82167e6a555b42e0936a92d9b39dd5f2055397"
SELECTED="e0ad9593ed01c55caf30873b594a73b0876c99c10a9c2ba9d3d92b08a2c43470"
SEAL="c79d6d3cd7c664e6b1f9ace7a547f785cf81ca0230b7de1d876af18041455eff"
NEW_OWNER="learned-temporal"
SEGMENTS=(("serial_six_plasticity",64),("serial_six_segment_02",2),("serial_six_segment_03",2))
CONTRACT="dev231-seventh-owner-snapshot-preflight-v1"

def pin(heads):
    return _hash([[o,p,list(w),rev,h,origin] for (o,p),(w,rev,h,origin) in sorted(heads.items())])

def extended(heads,owners):
    owners=set(owners)
    require(len(owners)==6 and NEW_OWNER not in owners
            and set(heads)=={(o,p) for o in owners for p in ["",*sorted(owners-{o})]}
            and all(len(v[0])==32 and all(math.isfinite(x) for x in v[0]) for v in heads.values()),
            "seventh exact six-owner base")
    neutral=(tuple([0.]*32),0,"","neutral")
    result={**heads,**{(o,NEW_OWNER):neutral for o in owners},
            **{(NEW_OWNER,p):neutral for p in ["",*sorted(owners)]}}
    require(len(result)==49 and all(result[k]==v for k,v in heads.items()),"seventh neutral extension")
    return result

def one(db,sql,params=()):
    rows=db.execute(sql,params).fetchall();require(len(rows)==1,"seventh exact single journal row")
    return rows[0]

def snapshot(db,report):
    require(db.execute("PRAGMA quick_check").fetchall()==[("ok",)],"seventh source SQLite integrity")
    event_raw,event_pin=one(db,"SELECT record,sha FROM serial_evolved_perception_event_v1")
    event=json.loads(event_raw);session=event["session"]
    require(_hash(event)==event_pin==REVISION and report["revision"]==event
            and report["revision_pass"] is True and len(report["gates"])==14 and all(report["gates"].values())
            and one(db,"SELECT session,sha FROM serial_evolved_perception_head_v1")== (session,REVISION)
            and event["native_execution_authorized"] is False and event["admission_authorized"] is False
            and event["registry"]=={**event["old_registry"],"26":17}
            and event["current_heads_sha256"]==HEAD_PIN,"seventh exact accepted perception snapshot")
    raw,h=one(db,"SELECT event,sha FROM social_serial_six_admission_v1")
    a=json.loads(raw);require(_hash(a)==h==ADMISSION and a["session"]==session
                             and a["current"]==event["population_sha256"],"seventh exact original admission")
    heads={(o,p):(tuple(w),rev,h,origin) for o,p,w,rev,h,origin in a["heads"]}
    require(len(heads)==36 and pin(heads)==a["heads_sha256"],"seventh admission head pin")
    nsteps=0;last=None
    for namespace,expected in SEGMENTS:
        raw,gpin=one(db,"SELECT record,sha FROM "+namespace+"_grant_v1");g=json.loads(raw)
        require(_hash(g)==gpin and g["heads_sha256"]==pin(heads) and g["session"]==session
                and g["population_sha256"]==event["population_sha256"]
                and g["admission_sha256"]==ADMISSION and (last is None or g["prior_checkpoint_sha256"]==last),
                "seventh exact segment grant ancestry")
        journal=db.execute("SELECT sequence,record,sha FROM "+namespace+"_checkpoints_v1 ORDER BY sequence").fetchall()
        require(len(journal)==len(g["schedule"])+1,"seventh exact checkpoint length")
        prev=g["prior_checkpoint_sha256"]
        for i,(seq,raw,h) in enumerate(journal):
            cp=json.loads(raw)
            require(seq==i==cp["sequence"] and _hash(cp)==h and cp["previous_sha256"]==prev
                    and cp["grant_sha256"]==gpin and cp["population_sha256"]==g["population_sha256"],
                    "seventh exact checkpoint ancestry")
            prev=h
        base=dict(heads);rows=db.execute("SELECT record,sha FROM "+namespace+"_steps_v1 ORDER BY rowid").fetchall()
        require(len(rows)==expected,"seventh exact measured step count")
        for raw,h in rows:
            x=json.loads(raw);key=(x["owner"],x["peer"]);w,rev,old,origin=heads[key];bw,br,bh,bo=base[key]
            require(_hash(x)==h and x["session"]==session and x["grant_sha256"]==gpin
                    and x["owner"] in g["mutable_owners"] and x["revision"]==rev+1
                    and x["previous_sha256"]==old and x["base_sha256"]==bh and x["base_origin"]==bo
                    and x["base_weights_sha256"]==_hash(list(bw)),"seventh exact step lineage")
            rr,rh=one(db,"SELECT receipt,receipt_sha FROM social_episodes_v1 WHERE session=? AND episode=?",(session,x["episode"]))
            receipt=json.loads(rr);imp=receipt["impulse"];t=torch.tensor(imp,dtype=torch.float32)
            oldw=torch.tensor(w,dtype=torch.float32);before=float(oldw@t)
            lr=.15 if not key[1] else .2
            new=oldw+lr*(x["reward"]-before)*t
            require(_hash(receipt)==rh and _hash(imp)==x["impulse_sha256"] and len(imp)==32
                    and all(v in (0.,1.) for v in imp) and sum(imp)==1.
                    and x["reward"] in (-1.,0.,1.) and x["lr"]==lr and before==x["before"]
                    and new.tolist()==x["weights"] and float(new@t)==x["after"]
                    and any(u["sha256"]==h and u["owner"]==key[0] and u["peer"]==key[1] for u in receipt["updates"]),
                    "seventh exact measured SGD arithmetic")
            heads[key]=(tuple(x["weights"]),x["revision"],h,x["contract"]);nsteps+=1
        cp=json.loads(journal[-1][1]);last=journal[-1][2]
        require(cp["heads_sha256"]==pin(heads)
                and one(db,"SELECT session,sequence,sha FROM "+namespace+"_head_v1")== (session,len(journal)-1,last),
                "seventh exact segment final heads")
    require(last==FINAL==event["prior_checkpoint_sha256"] and pin(heads)==HEAD_PIN and nsteps==68
            and all(v[0][17]==0. for v in heads.values()),"seventh exact evolved head state")
    count=one(db,"SELECT count(*) FROM social_episodes_v1 WHERE session=?",(session,))[0]
    require(count==1346 and g["required_bytes"]==891496 and g["weight_budget_bytes"]==1048576,
            "seventh exact historical source size")
    return event,g,heads,nsteps,count

def project(grant,heads,child):
    owners=grant["owners"];new=extended(heads,owners)
    require(child.sha==SELECTED and child.m["weight_bytes"]==99576
            and child.m["source_sha256"]==owners["g"],"seventh exact qualified independent material")
    child.assert_live();old=grant["budget"];weight=grant["required_bytes"]+child.m["weight_bytes"]
    # For 7 owners each is in64 subsets; old subset costs repeat twice.
    # This is an upper envelope for recurrence calls, not physical allocation.
    subsets=2**7;per_owner=2**6;steps=7*per_owner;new_calls=per_owner*STEPS
    required={"subsets":subsets,"oracle_calls":subsets,"owner_steps":steps,
              "native_forwards_upper_envelope":2*old["native_forwards"]+new_calls,
              "new_owner_native_forwards_if_all_subsets":new_calls,
              "new_owner_logical_recurrence_steps":per_owner*sum(range(1,STEPS+1))}
    require(weight<=grant["weight_budget_bytes"] and old["subsets"]<subsets
            and old["owner_steps"]<steps and old["native_forwards"]<new_calls,
            "seventh inherited limits must refuse expansion")
    return {"old_heads":len(heads),"new_neutral_heads":len(new)-len(heads),"projected_heads":len(new),
            "old_heads_sha256":pin(heads),"projected_heads_sha256":pin(new),
            "projected_owned_bytes":weight,"old_owned_bytes":grant["required_bytes"],
            "new_owned_bytes":child.m["weight_bytes"],"weight_budget_bytes":grant["weight_budget_bytes"],
            "remaining_owned_bytes":grant["weight_budget_bytes"]-weight,"required_intervention_counts":required,
            "existing_episode_budget":old,"existing_episode_budget_sufficient":False,
            "buffer_budget_requires_actual_peer_plan":True,"physical_memory_acceptance":False,
            "runtime_changed":False,"admission_authorized":False,"learning_authorized":False}

def measure(revision,material,qualification,out):
    require(digest(revision)==REVISION_ZIP and digest(material)==MATERIAL_ZIP,"seventh original artifact ZIP pins")
    q=json.loads(qualification.read_text())
    require(_hash(q)==QUALIFICATION and q["qualification_pass"] is True
            and q["selected_sha256"]==SELECTED and q["cases"]==158
            and q["seal_sha256"]==SEAL and all(q["scientific"].values()),
            "seventh exact positive frozen qualification")
    with tempfile.TemporaryDirectory(prefix="dev231-snapshot-") as tmp:
        root=Path(tmp);dbpath=root/"live.sqlite";candidate=root/"candidate";candidate.mkdir()
        with zipfile.ZipFile(revision) as z:
            dbpath.write_bytes(z.read("live.sqlite"));report=json.loads(z.read("report.json"))
        with zipfile.ZipFile(material) as z:
            seal=json.loads(z.read("staged/seal.json"))
            require(_hash(seal)==SEAL and seal["selected"]=="227001-trained"
                    and seal["candidates"][seal["selected"]]["sha256"]==SELECTED,"seventh exact candidate seal")
            for f in ("manifest.json","weights.safetensors"):
                (candidate/f).write_bytes(z.read("staged/candidates/227001-trained/"+f))
        before=digest(dbpath);db=sqlite3.connect(dbpath.as_uri()+"?mode=ro",uri=True)
        try:
            event,grant,heads,steps,count=snapshot(db,report)
            child=TemporalCandidate(candidate,expected_sha256=SELECTED);plan=project(grant,heads,child)
            child.assert_live();child.t.clear()
        finally:db.close()
        require(digest(dbpath)==before,"seventh exact source database unchanged")
    result={"contract":CONTRACT,"status":"COMPLETED","preflight_pass":True,
            "disposition":"WEIGHTS_FIT_EPISODE_BUDGET_REVISION_REQUIRED",
            "source_revision_sha256":REVISION,"source_checkpoint_sha256":FINAL,
            "source_database_sha256":before,"source_unchanged":True,"qualification_sha256":QUALIFICATION,
            "candidate_sha256":SELECTED,"recomputed_sgd_steps":steps,"prior_session_episodes":count,
            "plan":plan,"full_application_readback":False,"native_population_episodes":0,
            "runtime_changed":False,"admission_authorized":False}
    out.mkdir(parents=True,exist_ok=False);_write(out/"report.json",result);return result

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("revision","material","qualification","output"):p.add_argument("--"+k,type=Path,required=True)
    a=p.parse_args();torch.set_num_threads(2);print(json.dumps(measure(a.revision,a.material,a.qualification,a.output),indent=2))
