"""dev98: matched real heterogeneous population from both dev95 controls."""
import argparse
import gc
import json
import random
import zipfile
from pathlib import Path
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.qwen3_fragments import MODEL_ID,REVISION,extract,FragmentStore,_hash,_write
from vibeweights.fragment_adapters import FrozenPrefix,FragmentCompetence
from vibeweights.fragment_multiport import MultiPortFragmentCore,MultiPortMemo,unpack_ports
from vibeweights.social_learning import SocialFragmentCore,SocialPopulation
from vibeweights.social_selection import _source,evaluate_selection
from vibeweights.blind_fragment import BlindFragmentCore,BlindNativePool
from vibeweights.looped_wsp import LoopedParityCore
from vibeweights.looped_wsp_social import LoopedPortCore
from vibeweights.fragment_multiport import pack_ports
from vibeweights.logical_workload import measure,_add,empty
from vibeweights.factory import digest as file_digest
from archive_material_snapshots import verify as verify_archive
from vibeweights.latent_impulse import LatentImpulse
from vibeweights.evolution_checkpoint import read_exact_zip,read_checkpoint,write_checkpoint,digest
from probe_preserved_evolution import schedule,stats,PIN,ORIGIN_POPULATION
from probe_continuous_evolution import history,held_suite
from probe_real_fragment_social import SENT_USAGE,FORM_USAGE
from probe_social_credit import NEW_SENT,NEW_FORM
from probe_broader_competence import datasets
from probe_native_readout import fresh as native_readout_fixtures
from probe_three_domain_population import TRAIN_INSTRUCTIONS,task,Distractor
from blind_evolution_fixtures import FINAL_INSTRUCTIONS,FINAL_TEXTS
from three_domain_perception_fixtures import FINAL_INSTRUCTIONS as SELECT_INSTRUCTIONS
from multiport_acquisition_fixtures import ADMISSION as SELECT_TEXTS
from preserved_evolution_fixtures import TEXTS as REPLAY_TEXTS,INSTRUCTIONS as REPLAY_INSTRUCTIONS
from continuous_evolution_fixtures import TEXTS,INSTRUCTIONS
from lineage_reproduction_fixtures import TEXTS as NEW_TEXTS,INSTRUCTIONS as NEW_INSTRUCTIONS
from lineage_variant_fixtures import TEXTS as VARIANT_TEXTS,INSTRUCTIONS as VARIANT_INSTRUCTIONS
from random_weight_fixtures import TEXTS as RANDOM_TEXTS,INSTRUCTIONS as RANDOM_INSTRUCTIONS
from full_generation_fixtures import TEXTS as MATERIAL_TEXTS,INSTRUCTIONS as MATERIAL_INSTRUCTIONS

PINS={
    "recall_training":(15421800266,"eb61ff62732a4510acbc023cfd6818a029e2a5d0677bac96bbfee66c5a2bb646","26ada0e577b9c0250b101b10258d19ff25bb59fe4432cfcda8d33e3cf87c354c"),
    "no_recall_training":(15422080027,"84a3550a6d3bbf056f04e8d84e1fd0f9674a78a57641befb0812cf9836d549c1","bb99e9b5bdae4c154177b7ae62f946853d6972c791ba27b1c04827d1a2f74595")}
ARMS=("recall_training","no_recall_training")
POLICY="composite-alternatives-v1"
BOUNDARY="variant-practice-383"
START_BRANCH="mutation"
N=224
CHILD="w0"

def metrics(rows,pop):
    out=stats(rows,pop)
    out.update(next_child_evaluations=sum(bool({"u4","u5"}&set(r.get("evaluated_members",r["members"]))) for r in rows),
               next_child_positive=sum(r["verified"] and any(r["marginal"].get(k,0)>0 for k in ("u4","u5")) for r in rows),
               next_child_positive_solo=sum(any(r["isolated_activation"]["solo"].get(k,{}).get("utility",-2)>r["isolated_activation"]["empty"]["utility"] for k in ("u4","u5")) for r in rows))
    out.update(random_evaluations=sum('u6' in r.get('evaluated_members',r['members']) for r in rows),
               random_positive=sum(r['verified'] and r['marginal'].get('u6',0)>0 for r in rows),
               random_positive_solo=sum(r['isolated_activation']['solo'].get('u6',{}).get('utility',-2)>r['isolated_activation']['empty']['utility'] for r in rows))
    return out

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recall-artifact",type=Path,required=True)
    parser.add_argument("--no-recall-artifact",type=Path,required=True)
    parser.add_argument("--arm",choices=ARMS,required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--recall-control",type=Path,required=True)
    parser.add_argument("--no-recall-control",type=Path,required=True)
    parser.add_argument("--wsp-source",type=Path,required=True)
    parser.add_argument("--pins",type=Path,required=True)
    parser.add_argument("--recover-artifact",type=Path)
    args=parser.parse_args();root=args.output.resolve();root.mkdir(parents=True,exist_ok=False)
    checkpoints={}
    artifacts=root/"original"
    for arm,path in zip(ARMS,(args.recall_artifact,args.no_recall_artifact)):
        artifact_id,outer_sha,checkpoint_sha=PINS[arm]
        outer=read_exact_zip(path,expected_sha256=outer_sha,
            members={"checkpoint.zip","checkpoint-receipt.json","report.json"})
        transport=root/f"{arm}-checkpoint.zip";transport.write_bytes(outer["checkpoint.zip"])
        manifest,files=read_checkpoint(transport,expected_sha256=checkpoint_sha)
        if json.loads(outer["checkpoint-receipt.json"])!={"sha256":checkpoint_sha,"manifest":manifest} or files["report.json"]!=outer["report.json"]:
            raise ContractError("variant checkpoint receipt")
        meta=manifest["metadata"];previous=json.loads(files["report.json"])
        if (meta["round"]!=88 or meta["arm"]!=arm or meta["model_id"]!=MODEL_ID or meta["revision"]!=REVISION
            or meta["experimental_only"] is not True or previous["status"]!="COMPLETED"
            or previous["arm"]!=arm or previous["reproduction"]["mutation"]["status"]!="STAGED_EXPERIMENTAL"
            or set(meta["branches"])!={"control","mutation","recombination"}):
            raise ContractError("random source metadata")
        state=meta["branches"][START_BRANCH]
        if state!=previous["branches"][START_BRANCH]["source_after"] or state["episode_count"]!=2628:
            raise ContractError("random source state")
        for name,pin in PIN.items():
            raw=files["original/"+name]
            if digest(raw)!=pin:raise ContractError("variant original member pin")
            dest=artifacts/name;dest.parent.mkdir(parents=True,exist_ok=True)
            if dest.exists():
                if dest.read_bytes()!=raw:raise ContractError("variant original mismatch")
            else:dest.write_bytes(raw)
        for name in ("manifest.json","adapter.safetensors"):
            dest=root/arm/"u4"/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(files["u4/"+name])
        for branch in meta["branches"]:
            (root/f"{arm}-{branch}.sqlite").write_bytes(files[f"{branch}.sqlite"])
        checkpoints[arm]=(state,previous,files[f"{START_BRANCH}.sqlite"],files["report.json"])
    prior=json.loads((artifacts/"report.json").read_text())
    pins=json.loads(args.pins.read_text())["artifacts"]
    controls={}
    for arm,path in zip(ARMS,(args.recall_control,args.no_recall_control)):
        pin=next(p for p in pins if p["arm"]==arm and p["treatment"]=="control")
        verify_archive(path,pin)
        with zipfile.ZipFile(path) as z:
            raw=z.read("generation-2/population.sqlite")
            previous=json.loads(z.read("report.json"))
        (root/f"{arm}-dev95.sqlite").write_bytes(raw)
        controls[arm]=(pin,previous,raw)
    control_pin,control_previous,control_bytes=controls[args.arm]
    checkpoint_sha=PINS[args.arm][2];expected,previous,start_bytes,previous_bytes=checkpoints[args.arm]
    from huggingface_hub import snapshot_download
    from transformers import AutoTokenizer
    snapshot=Path(snapshot_download(repo_id=MODEL_ID,revision=REVISION,
        allow_patterns=['config.json','model.safetensors','LICENSE','tokenizer.json',
                        'tokenizer_config.json','vocab.json','merges.txt','special_tokens_map.json']))
    tok=AutoTokenizer.from_pretrained(str(snapshot),local_files_only=True,trust_remote_code=False)
    def tokens(t):return tuple(tok.encode(t,add_special_tokens=False))
    def cases(g):return [(tokens(t),y) for t,y in g]
    extract(snapshot,root/'fragments',model_id=MODEL_ID,revision=REVISION,origin='PRETRAINED',scales=[6,8,16])
    if json.loads((root/'fragments/manifest.json').read_text())!=json.loads((artifacts/'fragments/manifest.json').read_text()):
        raise ContractError('replay source manifest differs')
    store=FragmentStore(root/'fragments',device='cpu',max_tokens=63)
    cores=[]
    for i,name in enumerate(('sent','form','relation')):
        manifest=prior['parents'][name]['manifest'];ref=manifest['core']
        enc=FrozenPrefix(store,ref['stop'],pooling=manifest['pooling'])
        core=SocialFragmentCore(f'e{i}',FragmentCompetence(enc,artifacts/name))
        cores.append(MultiPortFragmentCore(core,port=i,count=3))
    source=FrozenPrefix(store,16,pooling='token-l2-mean-v1')
    impulse=LatentImpulse(source,artifacts/'impulse');impulse_sha=impulse.sha256
    tv=[[impulse.encode(tokens(v)) for v in g] for g in TRAIN_INSTRUCTIONS]
    hv=[[impulse.encode(tokens(v)) for v in g] for g in INSTRUCTIONS]
    replay_hv=[[impulse.encode(tokens(v)) for v in g] for g in REPLAY_INSTRUCTIONS]
    fresh_hv=[[impulse.encode(tokens(v)) for v in g] for g in NEW_INSTRUCTIONS]
    variant_hv=[[impulse.encode(tokens(v)) for v in g] for g in VARIANT_INSTRUCTIONS]
    random_hv=[[impulse.encode(tokens(v)) for v in g] for g in RANDOM_INSTRUCTIONS]
    material_hv=[[impulse.encode(tokens(v)) for v in g] for g in MATERIAL_INSTRUCTIONS]
    # Environment/evaluator chooses a task. Every head sees exactly the
    # same frozen latent instruction. No family ID or goal mask enters core.
    masks=tuple(range(1,8))
    def instruction(mask,style):
        letters=("A","B","C")
        text=(
          ("whether passage A is favorable","whether passage B is a question","whether the relation in passage C is valid"),
          ("the positive appraisal of passage A","the interrogative form of passage B","the validity of the spatial claim in C"),
          ("approval in text A","inquiry status of text B","the truth of the location deduction in C"),
          ("the favorable character of the first passage","whether the middle passage asks for information","whether the last spatial conclusion follows"),
          ("the polarity of the opening remark","whether the middle utterance is interrogative","the consistency of the final relative-position claim"))
        bits=("whether the number of ones in sequence {} is odd",
              "the odd parity of bit string {}","whether binary sequence {} has an odd count of ones",
              "whether the count of one symbols in {} is odd","the oddness of the number of ones in binary sequence {}")
        return ("Assess " if style<3 else "Determine ")+"; ".join(bits[style].format(letters[i]) if mask&(1<<i) else text[style][i] for i in range(3))+"."
    new_instructions={(m,k):tokens(instruction(m,k)) for m in masks for k in range(5)}
    if len(set(new_instructions.values()))!=35:raise ContractError("constructed instruction overlap")
    old_instructions={tokens(v) for table in (TRAIN_INSTRUCTIONS,FINAL_INSTRUCTIONS,SELECT_INSTRUCTIONS,REPLAY_INSTRUCTIONS,
        INSTRUCTIONS,NEW_INSTRUCTIONS,VARIANT_INSTRUCTIONS,RANDOM_INSTRUCTIONS,MATERIAL_INSTRUCTIONS) for group in table for v in group}
    if set(new_instructions.values())&old_instructions:raise ContractError("constructed prior instruction overlap")
    vectors={key:impulse.encode(v) for key,v in new_instructions.items()}
    zero,one=tokens("0"),tokens("1")
    if len(zero)!=1 or len(one)!=1 or zero==one:raise ContractError("constructed bit transport")
    alphabet=(zero[0],one[0]);transport_sha=file_digest(snapshot/"tokenizer.json")
    kernel=LoopedParityCore(args.wsp_source)
    del impulse,source;gc.collect()
    pool=BlindNativePool(FragmentStore(root/'fragments',device='cpu',max_tokens=128),separator=tok.eos_token_id)
    def base_cores(db,arm=args.arm):
        extra=[BlindFragmentCore(pool,artifacts/f'u{i}',evidence_store=db if i>=2 else None) for i in range(4)]
        extra.append(BlindFragmentCore(pool,root/arm/"u4",evidence_store=db))
        return [*[MultiPortMemo(c) for c in cores],Distractor(),*extra]
    def pop(db,arm=args.arm,*,constructed=False,restored_kernel=None):
        base=base_cores(db,arm)
        if constructed:base.append(LoopedPortCore(CHILD,restored_kernel or kernel,count=3,alphabet=alphabet,transport_sha256=transport_sha))
        return SocialPopulation(db,base,
            width=17,credit_policy='isolated-activation-v2',self_credit_policy='directional-v1',
            impulse_source_sha256=impulse_sha,reference_abi='signed-binary-multiport-v1',experimental_policy='blind-fragment-v1')
    origin=Cooperation(root/f"{args.arm}-dev95.sqlite")
    other_arm=ARMS[1-ARMS.index(args.arm)]
    other=Cooperation(root/f"{other_arm}-dev95.sqlite")
    try:
        p=pop(origin);state=_source(p,"s")
        if state!=control_pin["source_after"] or state["episode_count"]!=2820 or _source(pop(other,arm=other_arm),"s")!=controls[other_arm][0]["source_after"]:
            raise ContractError("constructed exact dev95 control state")

        blocked,parts,history0=history(origin);blocked2,parts2,history2=history(other)
        blocked|=blocked2
        for i in range(3):parts[i]|=parts2[i]
        if history0[:1476]!=history2[:1476] or history0[-1][0]!="material-practice-191" or history2[-1][0]!="material-practice-191":
            raise ContractError("constructed common ancestor")
        for arm in ARMS:
            for branch in ("control","mutation","recombination"):
                db=Cooperation(root/f"{arm}-{branch}.sqlite")
                try:
                    b,ps,_=history(db);blocked|=b
                    for i in range(3):parts[i]|=ps[i]
                finally:db.close()
        suites={"material":held_suite([cases(g) for g in MATERIAL_TEXTS],material_hv,seed=95000,oracle_id="material-held-v1")}
        historical=[("replay",REPLAY_TEXTS,replay_hv,19100,"blind-replay-held-v1"),
                    ("continuous",TEXTS,hv,84000,"continuous-held-v1"),
                    ("lineage",NEW_TEXTS,fresh_hv,86000,"lineage-held-v1"),
                    ("variant",VARIANT_TEXTS,variant_hv,88000,"variant-held-v1"),
                    ("random",RANDOM_TEXTS,random_hv,90000,"random-held-v1")]
        prior_held={_hash(list(c["payload"])) for c in suites["material"]}
        for _,texts,vec,seed,oid in historical:
            prior_held.update(_hash(list(c["payload"])) for c in held_suite([cases(g) for g in texts],vec,seed=seed,oracle_id=oid))
        if len(prior_held)!=336 or prior_held&blocked:raise ContractError("constructed prior held overlap")
        old=datasets()["relation"];clean,shift=native_readout_fixtures()
        usage=[cases(SENT_USAGE+NEW_SENT),cases(FORM_USAGE+NEW_FORM),cases(old[2]+clean["relation"]+shift["relation"])]
        held_text=[cases(g) for g in MATERIAL_TEXTS]
        for i in range(3):
            if {x for x,_ in usage[i]}&{x for x,_ in held_text[i]} or parts[i]&{x for x,_ in held_text[i]}:
                raise ContractError("constructed text split")
            if any(set(x)<=set(alphabet) for x,_ in usage[i]+held_text[i]):
                raise ContractError("constructed ambiguous text transport")
        rng=random.Random(98001)
        def binary(y,held):
            # Labels exist only in this independent environment/oracle.
            while True:
                seq=tuple(rng.randrange(2) for _ in range(rng.randrange(9,15) if held else rng.randrange(3,9)))
                if sum(seq)%2==y:return tuple(alphabet[b] for b in seq),y
        def row(mask,labels,held,index):
            bank=held_text if held else usage
            examples=[binary(y,held) if mask&(1<<i) else rng.choice([e for e in bank[i] if e[1]==y])
                      for i,y in enumerate(labels)]
            payload,oracle=task(6,examples)
            style=3+index%2 if held else index%3
            return {"family":f"mix-{mask}","impulse":vectors[mask,style],"payload":payload,"oracle":oracle,
                    "oracle_id":"wsp-held-v1" if held else "wsp-practice-v1","seed":rng.randrange(2**63)}
        used=blocked|prior_held
        fresh=[]
        for mask in masks:
            for i in range(8):
                labels=tuple((i>>j)&1 for j in range(3))
                for _ in range(1000):
                    c=row(mask,labels,True,i);key=_hash(list(c["payload"]))
                    if key not in used:used.add(key);fresh.append(c);break
                else:raise ContractError("constructed held budget")
        suites["mixed"]=fresh
        practice=[];order=[m for m in masks for _ in range(32)];rng.shuffle(order)
        for i,m in enumerate(order):
            for _ in range(1000):
                c=row(m,tuple(rng.randrange(2) for _ in range(3)),False,i);key=_hash(list(c["payload"]))
                if key not in used:used.add(key);practice.append(c);break
            else:raise ContractError("constructed practice budget")
        if len(practice)!=N or len(fresh)!=56:raise ContractError("constructed schedule")
        hashes=[_hash(list(c["payload"])) for c in practice]
        recall=args.arm=="recall_training"
        def summarize(rows,cases):
            result={"cases":len(rows),"passed":sum(r["verified"] for r in rows),"core_calls":sum(r["core_calls"] for r in rows),
                "constructed_evaluated":0,"constructed_self_activated":0,"constructed_shots":0,
                "constructed_positive":0,"joint_positive_with_other_core":0,"families":{}}
            for r,c in zip(rows,cases):
                f=result["families"].setdefault(c["family"],{"cases":0,"passed":0,"positive":0,"joint_positive":0})
                f["cases"]+=1;f["passed"]+=int(r["verified"])
                result["constructed_evaluated"]+=int(CHILD in r.get("evaluated_members",r["members"]))
                result["constructed_self_activated"]+=int(CHILD in r["self_activated"])
                result["constructed_shots"]+=int(CHILD in r["shot_ids"])
                if r["verified"] and r["marginal"].get(CHILD,0)>0:
                    result["constructed_positive"]+=1;f["positive"]+=1
                    if any(k!=CHILD and v>0 for k,v in r["marginal"].items()):
                        result["joint_positive_with_other_core"]+=1;f["joint_positive"]+=1
            return result
        def evaluate(z,keys=("material","mixed")):
            before=_source(z,"s");result={}
            for key in keys:
                result[key]={}
                for mode,flag in (("recall",True),("no_recall",False)):
                    copy=Cooperation()
                    try:
                        z.db.backup(copy.db)
                        q=pop(copy,constructed=CHILD in z.cores,restored_kernel=z.cores[CHILD]._kernel if CHILD in z.cores else None);rows=[];work=empty()
                        for i,c in enumerate(suites[key]):
                            r=q.run("s",f"{key}-held-{i}",c["impulse"],c["payload"],c["oracle"],
                                oracle_id=c["oracle_id"],seed=c["seed"],learn=False,recall=flag,proposal_policy=POLICY)
                            rows.append(r);_add(work,measure(q,r))
                        if _source(q,"s")["heads_sha256"]!=before["heads_sha256"] or any(r["updates"] for r in rows):
                            raise ContractError("constructed frozen heads changed")
                        result[key][mode]={"metrics":summarize(rows,suites[key]),"workload":work,"cases":[
                            {"payload_sha256":_hash(list(c["payload"])),"family":c["family"],"verified":r["verified"],
                             "utility":r["utility"],"members":r["members"],"constructed_positive":bool(r["verified"] and r["marginal"].get(CHILD,0)>0)}
                            for c,r in zip(suites[key],rows)]}
                    finally:copy.close()
            if _source(z,"s")!=before:raise ContractError("constructed frozen origin changed")
            return result
        def verify_restored(metadata,loaded,sealed_sha,report,*,recovered):
            # Independently instantiate the original constructed kernel from
            # checkpoint bytes; use the immutable impulse identity, never
            # the transport archive digest, when rebuilding the population.
            if (metadata!={"round":98,"arm":args.arm,"experimental_only":True,"model_id":MODEL_ID,"revision":REVISION,
                    "origin":state,"branches":{k:v["source_after"] for k,v in report["branches"].items()},"constructed":kernel.provenance}
                or report["status"]!="COMPLETED" or report["source"]!=state or report["arm"]!=args.arm
                or report["origin_pin"]!=control_pin or report["kernel"]!=kernel.provenance
                or report["alphabet"]!=list(alphabet) or report["transport_sha256"]!=transport_sha
                or report["practice_sha256"]!=hashes or report["held_sha256"]!=[_hash(list(c["payload"])) for c in fresh]
                or set(report["branches"])!={"control","constructed"}):
                raise ContractError("constructed saved trial identity")
            original={f"original/{name}":(artifacts/name).read_bytes() for name in PIN}
            original.update({"u4/"+name:(root/args.arm/"u4"/name).read_bytes() for name in ("manifest.json","adapter.safetensors")})
            original.update({"constructed/"+name:(args.wsp_source/name).read_bytes() for name in
                             ("LICENSE","weights/networks/parity.json","weights/networks/parity.npz")})
            original["origin.sqlite"]=control_bytes
            if (set(loaded)!=set(original)|{"control.sqlite","constructed.sqlite","report.json"}
                or any(loaded[k]!=v for k,v in original.items())
                or json.loads(loaded["report.json"])!=report):
                raise ContractError("constructed saved members")
            restored_root=root/"restored-wsp"
            for name in ("LICENSE","weights/networks/parity.json","weights/networks/parity.npz"):
                dest=restored_root/name;dest.parent.mkdir(parents=True,exist_ok=True)
                dest.write_bytes(loaded["constructed/"+name])
            reloaded_kernel=LoopedParityCore(restored_root)
            for label in ("control","constructed"):
                path=root/f"restored-{label}.sqlite";path.write_bytes(loaded[label+".sqlite"])
                db=Cooperation(path)
                try:
                    q=pop(db,constructed=label=="constructed",restored_kernel=reloaded_kernel)
                    expected_state=metadata["branches"][label]
                    if _source(q,"s")!=expected_state or expected_state["episode_count"]!=2820+N:
                        raise ContractError("constructed restored state")
                    _,_,h=history(db)
                    if h[:len(history0)]!=history0 or [x[0] for x in h[len(history0):]]!=[f"wsp-practice-{i}" for i in range(N)]:
                        raise ContractError("constructed restored history prefix")
                    rows=[json.loads(raw) for (raw,) in db.db.execute(
                        "SELECT receipt FROM social_episodes_v1 WHERE session=? ORDER BY rowid",("s",))][len(history0):]
                    if ([_hash(r["payload"]) for r in rows]!=hashes
                        or summarize(rows,practice)!=report["branches"][label]["practice"]):
                        raise ContractError("constructed restored practice evidence")
                    if label=="constructed":
                        selection=report["branches"][label]["selection"]
                        raw=db.db.execute("SELECT report FROM social_selection_reports_v1 WHERE id=? AND session=?",
                                          (selection["id"],"s")).fetchone()
                        if raw is None:raise ContractError("constructed restored selection missing")
                        saved=json.loads(raw[0])
                        if _hash(saved)!=selection["id"] or any(saved[k]!=v for k,v in selection.items() if k!="id"):
                            raise ContractError("constructed restored selection evidence")
                    # Repeat the frozen independent evaluation from the exact
                    # recovered state, not the learning episodes. This also
                    # exercises the original weights read from the checkpoint.
                    if recovered and evaluate(q)!=report["branches"][label]["final"]:
                        raise ContractError("constructed recovered evaluation parity")
                    if _source(q,"s")!=expected_state:raise ContractError("constructed recovery changed state")
                finally:db.close()
            print(json.dumps({"status":"COMPLETED","arm":args.arm,"checkpoint_sha256":sealed_sha,"source":state,
                "kernel":kernel.provenance,"practice_sha256":hashes,"held_sha256":report["held_sha256"],
                "before":{k:{m:v["metrics"] for m,v in modes.items()} for k,modes in report["before"].items()},
                "branches":{k:{"practice":v["practice"],"final":{s:{m:r["metrics"] for m,r in modes.items()} for s,modes in v["final"].items()},
                              "source_after":v["source_after"],"selection":v.get("selection")} for k,v in report["branches"].items()},
                "paired":report["paired"],"restart_verified":True,"recovered_original_trial":recovered,
                "frozen_reverification":recovered},indent=2))
            return 0
        if args.recover_artifact:
            pins98={
                "recall_training":"3e14164dcdbc9b98147d031a45385df0d93c9fb4b90615c11298fa8ba1c31815",
                "no_recall_training":"1ad1ddcea81bdb2000072286caae131246739e9760b442e8e26b4e33c18eaba8"}
            outer=read_exact_zip(args.recover_artifact,expected_sha256=pins98[args.arm],
                members={"checkpoint.zip","checkpoint-receipt.json","report.json"})
            sealed_sha=digest(outer["checkpoint.zip"])
            (root/"checkpoint.zip").write_bytes(outer["checkpoint.zip"])
            manifest,loaded=read_checkpoint(root/"checkpoint.zip",expected_sha256=sealed_sha)
            if (json.loads(outer["checkpoint-receipt.json"])!={"sha256":sealed_sha,"manifest":manifest}
                or loaded["report.json"]!=outer["report.json"]):
                raise ContractError("constructed recovery transport")
            report=json.loads(outer["report.json"])
            # Source artifacts and report are kept byte-identical.
            for name in ("checkpoint-receipt.json","report.json"):
                (root/name).write_bytes(outer[name])
            return verify_restored(manifest["metadata"],loaded,sealed_sha,report,recovered=True)
        before=evaluate(p)
        expected_final=control_previous["rounds"][-1]["evaluation"]["material"]
        for mode in ("recall","no_recall"):
            if before["material"][mode]["metrics"]["passed"]!=expected_final[mode]["metrics"]["passed"]:
                raise ContractError("constructed exact dev95 retention parity")
        report={"status":"COMPLETED","arm":args.arm,"source":state,"origin_pin":control_pin,
                "kernel":kernel.provenance,"alphabet":list(alphabet),"transport_sha256":transport_sha,
                "practice_sha256":hashes,"held_sha256":[_hash(list(c["payload"])) for c in fresh],
                "before":before,"branches":{}}
        for label in ("control","constructed"):
            db=Cooperation(root/f"result-{label}.sqlite")
            try:
                origin.db.backup(db.db);z=pop(db)
                if label=="constructed":
                    child=LoopedPortCore(CHILD,kernel,count=3,alphabet=alphabet,transport_sha256=transport_sha)
                    heads=_source(z,"s")["heads_sha256"]
                    z=z.extend("s",[child],expected_sha=_hash(z.spec))
                    if _source(z,"s")["heads_sha256"]!=heads or db.db.execute(
                        "SELECT COUNT(*) FROM social_heads_v1 WHERE owner=? OR peer=?",(CHILD,CHILD)).fetchone()[0]:
                        raise ContractError("constructed non-neutral admission")
                rows=[]
                for i,c in enumerate(practice):
                    r=z.run("s",f"wsp-practice-{i}",c["impulse"],c["payload"],c["oracle"],oracle_id=c["oracle_id"],
                        seed=c["seed"],recall=recall,learn=True,shots=int(i%2==0),empty_shots=int(i%2!=0),
                        cold_shots=True,shot_recall=True,peer_credit_policy="counterfactual-shot-v1",proposal_policy=POLICY)
                    if r["historical"]:raise ContractError("constructed replayed practice")
                    rows.append(r)
                after=_source(z,"s")
                if after["episode_count"]!=2820+N:raise ContractError("constructed practice count")
                result={"practice":summarize(rows,practice),"final":evaluate(z),"source_after":after}
                if label=="constructed":
                    selection=evaluate_selection(z,"s",CHILD,fresh,dependencies_clear=False,proposal_policy=POLICY,recall=recall)
                    result["selection"]={k:selection[k] for k in ("id","reason","metrics","families","retention_policy")}
                if _source(z,"s")!=after:raise ContractError("constructed assessment mutated state")
                report["branches"][label]=result
            finally:db.close()
        if _source(p,"s")!=state:raise ContractError("constructed original changed")
        # Paired natural (no shots) held comparisons across matched branches.
        report["paired"]={}
        for key in suites:
            report["paired"][key]={}
            for mode in ("recall","no_recall"):
                a=report["branches"]["control"]["final"][key][mode]["cases"]
                b=report["branches"]["constructed"]["final"][key][mode]["cases"]
                if [v["payload_sha256"] for v in a]!=[v["payload_sha256"] for v in b]:
                    raise ContractError("constructed evaluation mismatch")
                report["paired"][key][mode]={"gains":sum(not x["verified"] and y["verified"] for x,y in zip(a,b)),
                    "losses":sum(x["verified"] and not y["verified"] for x,y in zip(a,b))}
        _write(root/"report.json",report)
    finally:origin.close();other.close()
    members={f"original/{name}":(artifacts/name).read_bytes() for name in PIN}
    for name in ("manifest.json","adapter.safetensors"):
        members["u4/"+name]=(root/args.arm/"u4"/name).read_bytes()
    for name in ("LICENSE","weights/networks/parity.json","weights/networks/parity.npz"):
        members["constructed/"+name]=(args.wsp_source/name).read_bytes()
    members.update({"origin.sqlite":control_bytes,"control.sqlite":(root/"result-control.sqlite").read_bytes(),
        "constructed.sqlite":(root/"result-constructed.sqlite").read_bytes(),"report.json":(root/"report.json").read_bytes()})
    metadata={"round":98,"arm":args.arm,"experimental_only":True,"model_id":MODEL_ID,"revision":REVISION,
              "origin":state,"branches":{k:v["source_after"] for k,v in report["branches"].items()},"constructed":kernel.provenance}
    sealed_sha=write_checkpoint(root/"checkpoint.zip",members,metadata)
    manifest,loaded=read_checkpoint(root/"checkpoint.zip",expected_sha256=sealed_sha)
    if loaded!=members:raise ContractError("constructed checkpoint parity")
    _write(root/"checkpoint-receipt.json",{"sha256":sealed_sha,"manifest":manifest})
    return verify_restored(metadata,loaded,sealed_sha,report,recovered=False)

if __name__=="__main__":raise SystemExit(main())

