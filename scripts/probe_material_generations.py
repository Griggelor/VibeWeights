"""dev95: two real full-expert generations on both retained dev88 lineages."""
import argparse
import gc
import json
import random
import shutil
from pathlib import Path
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.qwen3_fragments import MODEL_ID,REVISION,extract,FragmentStore,_hash,_write
from vibeweights.fragment_adapters import FrozenPrefix,FragmentCompetence
from vibeweights.fragment_multiport import MultiPortFragmentCore,MultiPortMemo,unpack_ports
from vibeweights.social_learning import SocialFragmentCore,SocialPopulation
from vibeweights.social_selection import _source,evaluate_selection
from vibeweights.blind_fragment import BlindFragmentCore,BlindNativePool
from vibeweights.generation_cycle import advance_generation
from vibeweights.material_checkpoint import seal_material_checkpoint,restore_material_checkpoint,verify_material_checkpoint
from vibeweights.full_expert_mutation import FullExpertCore
from vibeweights.latent_impulse import LatentImpulse
from vibeweights.evolution_checkpoint import read_exact_zip,read_checkpoint,write_checkpoint,digest
from probe_preserved_evolution import schedule,stats,PIN,ORIGIN_POPULATION
from probe_continuous_evolution import history,held_suite
from probe_real_fragment_social import SENT_USAGE,FORM_USAGE
from probe_social_credit import NEW_SENT,NEW_FORM
from probe_broader_competence import datasets
from probe_native_readout import fresh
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
N=96
TREATMENTS=('control','clone','mutation')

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
    parser.add_argument("--treatment",choices=TREATMENTS,required=True)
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
    impulse=LatentImpulse(source,artifacts/'impulse');sha=impulse.sha256
    tv=[[impulse.encode(tokens(v)) for v in g] for g in TRAIN_INSTRUCTIONS]
    hv=[[impulse.encode(tokens(v)) for v in g] for g in INSTRUCTIONS]
    replay_hv=[[impulse.encode(tokens(v)) for v in g] for g in REPLAY_INSTRUCTIONS]
    fresh_hv=[[impulse.encode(tokens(v)) for v in g] for g in NEW_INSTRUCTIONS]
    variant_hv=[[impulse.encode(tokens(v)) for v in g] for g in VARIANT_INSTRUCTIONS]
    random_hv=[[impulse.encode(tokens(v)) for v in g] for g in RANDOM_INSTRUCTIONS]
    material_hv=[[impulse.encode(tokens(v)) for v in g] for g in MATERIAL_INSTRUCTIONS]
    del impulse,source;gc.collect()
    pool=BlindNativePool(FragmentStore(root/'fragments',device='cpu',max_tokens=128),separator=tok.eos_token_id)
    def base_cores(db,arm=args.arm):
        extra=[BlindFragmentCore(pool,artifacts/f'u{i}',evidence_store=db if i>=2 else None) for i in range(4)]
        extra.append(BlindFragmentCore(pool,root/arm/"u4",evidence_store=db))
        return [*[MultiPortMemo(c) for c in cores],Distractor(),*extra]
    def pop(db,arm=args.arm):
        return SocialPopulation(db,base_cores(db,arm),
            width=17,credit_policy='isolated-activation-v2',self_credit_policy='directional-v1',
            impulse_source_sha256=sha,reference_abi='signed-binary-multiport-v1',experimental_policy='blind-fragment-v1')
    origin=Cooperation(root/f"{args.arm}-{START_BRANCH}.sqlite")
    other_arm=ARMS[1-ARMS.index(args.arm)]
    other=Cooperation(root/f"{other_arm}-{START_BRANCH}.sqlite")
    try:
        p=pop(origin);state=_source(p,"s")
        if state!=expected or _source(pop(other,arm=other_arm),"s")!=checkpoints[ARMS[1-ARMS.index(args.arm)]][0]:
            raise ContractError("lineage exact database state")
        blocked,parts,history0=history(origin);blocked2,parts2,history2=history(other)
        blocked|=blocked2
        for i in range(3):parts[i]|=parts2[i]
        if history0[:1476]!=history2[:1476] or history0[-1][0]!=BOUNDARY or history2[-1][0]!=BOUNDARY:
            raise ContractError("random lineage common ancestor")
        for arm in ARMS:
            for branch in ("control","recombination"):
                db=Cooperation(root/f"{arm}-{branch}.sqlite")
                try:
                    b,ps,_=history(db);blocked|=b
                    for i in range(3):parts[i]|=ps[i]
                finally:db.close()
        suites={
            "replay":held_suite([cases(g) for g in REPLAY_TEXTS],replay_hv,seed=19100,oracle_id="blind-replay-held-v1"),
            "continuous":held_suite([cases(g) for g in TEXTS],hv,seed=84000,oracle_id="continuous-held-v1"),
            "lineage":held_suite([cases(g) for g in NEW_TEXTS],fresh_hv,seed=86000,oracle_id="lineage-held-v1"),
            "variant":held_suite([cases(g) for g in VARIANT_TEXTS],variant_hv,seed=88000,oracle_id="variant-held-v1"),
            "fresh":held_suite([cases(g) for g in RANDOM_TEXTS],random_hv,seed=90000,oracle_id="random-held-v1")}
        for i in range(3):
            old_tokens=parts[i]|{x for x,_ in cases(list(FINAL_TEXTS[i])+list(SELECT_TEXTS[i])+list(REPLAY_TEXTS[i])+list(TEXTS[i])+list(NEW_TEXTS[i])+list(VARIANT_TEXTS[i]))}
            new_tokens={x for x,_ in cases(RANDOM_TEXTS[i])}
            if len(new_tokens)!=16 or new_tokens&old_tokens:raise ContractError("lineage new text overlap")
        old_instructions={tokens(v) for table in (TRAIN_INSTRUCTIONS,FINAL_INSTRUCTIONS,SELECT_INSTRUCTIONS,REPLAY_INSTRUCTIONS,INSTRUCTIONS,NEW_INSTRUCTIONS,VARIANT_INSTRUCTIONS) for group in table for v in group}
        new_instructions={tokens(v) for group in RANDOM_INSTRUCTIONS for v in group}
        if len(new_instructions)!=28 or new_instructions&old_instructions:raise ContractError("lineage instruction overlap")
        held={_hash(list(c["payload"])) for suite in suites.values() for c in suite}
        if len(held)!=280 or held&blocked:raise ContractError("lineage holdout overlap")
        old=datasets()["relation"];clean,shift=fresh()
        usage=[cases(SENT_USAGE+NEW_SENT),cases(FORM_USAGE+NEW_FORM),cases(old[2]+clean["relation"]+shift["relation"])]
        # Reserve dev90 practice even though the retained origin predates it.
        dev90=schedule(usage,blocked|held,90001,384)
        prior_practice={_hash(list(task(g,e)[0])) for g,e,_ in dev90}
        for i in range(3):
            previous_tokens=parts[i]|{x for x,_ in cases(list(FINAL_TEXTS[i])+list(SELECT_TEXTS[i])+list(REPLAY_TEXTS[i])+list(TEXTS[i])+list(NEW_TEXTS[i])+list(VARIANT_TEXTS[i])+list(RANDOM_TEXTS[i]))}
            new={x for x,_ in cases(MATERIAL_TEXTS[i])}
            if len(new)!=16 or new&previous_tokens:raise ContractError("material fresh text overlap")
        new={tokens(v) for group in MATERIAL_INSTRUCTIONS for v in group}
        if len(new)!=28 or new&(old_instructions|new_instructions):raise ContractError("material fresh instruction overlap")
        suites["material"]=held_suite([cases(g) for g in MATERIAL_TEXTS],material_hv,seed=95000,oracle_id="material-held-v1")
        newheld={_hash(list(c["payload"])) for c in suites["material"]}
        if len(newheld)!=56 or newheld&(blocked|held|prior_practice):raise ContractError("material held overlap")
        practice=schedule(usage,blocked|held|prior_practice|newheld,95001,2*N)
        hashes=[_hash(list(task(g,e)[0])) for g,e,_ in practice]
        if len(set(hashes))!=2*N or set(hashes)&(blocked|held|prior_practice|newheld):raise ContractError("material practice overlap")
        recall=args.arm=="recall_training"

        def evaluate(z,keys,label):
            before=_source(z,"s");result={}
            for key in keys:
                result[key]={}
                for mode,flag in (("recall",True),("no_recall",False)):
                    copy=Cooperation()
                    try:
                        z.db.backup(copy.db)
                        q=SocialPopulation(copy,z.cores.values(),width=z.width,credit_policy=z.credit_policy,
                            impulse_source_sha256=z.impulse_source_sha256,head_policy=z.head_policy,
                            reference_abi=z.reference_abi,self_credit_policy=z.self_credit_policy,experimental_policy=z.experimental_policy)
                        rows=[]
                        for i,c in enumerate(suites[key]):
                            rows.append(q.run("s",f"{key}-held-{i}",c["impulse"],c["payload"],c["oracle"],
                                oracle_id=c["oracle_id"],seed=c["seed"],learn=False,recall=flag,proposal_policy=POLICY))
                        if _source(q,"s")["heads_sha256"]!=before["heads_sha256"] or any(r["updates"] for r in rows):
                            raise ContractError("material frozen changed heads")
                        result[key][mode]={"metrics":metrics(rows,q),"cases":[
                            {"payload_sha256":_hash(list(c["payload"])),"verified":r["verified"],"utility":r["utility"],
                             "new_evaluated":[k for k in r.get("evaluated_members",r["members"]) if k.startswith("r-")],
                             "new_positive":[k for k,v in r["marginal"].items() if k.startswith("r-") and r["verified"] and v>0]}
                            for c,r in zip(suites[key],rows)]}
                    finally:copy.close()
            if _source(z,"s")!=before:raise ContractError("material frozen changed origin")
            return result
        # Exact source hashes plus one independent historical parity suite.
        before=evaluate(p,("variant","material"),"baseline")
        final=previous["branches"][START_BRANCH]["phases"][-1]["evaluation"]["fresh"]
        for mode in ("recall","no_recall"):
            if any(before["variant"][mode]["metrics"][k]!=v for k,v in final[mode]["metrics"].items()):
                raise ContractError("material baseline parity")
        report={"status":"COMPLETED","arm":args.arm,"treatment":args.treatment,
            "origin_checkpoint":checkpoint_sha,"source":state,"practice_sha256":hashes,"before":before,"rounds":[]}
        output=root/"retained";output.mkdir()
        # The complete external baseline provenance/weights are pinned by the
        # original dev88 archive. Keep the two original source hashes here.
        _write(output/"origin-pins.json",{"model_id":MODEL_ID,"revision":REVISION,"pins":PINS,
              "start_branch":START_BRANCH,"original":PIN})
        current=Cooperation(root/"runtime-1.sqlite");origin.db.backup(current.db)
        z=pop(current);boundary=BOUNDARY
        try:
            for n in (1,2):
                start=(n-1)*N
                rows=[]
                for i,(g,e,seed) in enumerate(practice[start:start+N],start):
                    payload,oracle=task(g,e)
                    rows.append({"episode":f"material-practice-{i}","impulse":tv[g][i%len(tv[g])],
                        "payload":payload,"oracle":oracle,"oracle_id":"blind-use-v1","seed":seed})
                stage=root/f"round-{n}"
                z,out=advance_generation(z,"s",after_episode=boundary,oracle_id="blind-use-v1",
                    seed=95004+n,practice=rows,held=suites["material"],output=stage,
                    recall=recall,random_exploration=args.treatment!="control",
                    random_rate=0. if args.treatment=="clone" else .05,
                    max_births=0 if args.treatment=="control" else 1)
                if out["practice_sha256"]!=hashes[start:start+N] or len(out["new_ids"])!=(args.treatment!="control"):
                    raise ContractError("material matched generation schedule")
                evaluation=evaluate(z,("variant","material"),f"round-{n}")
                sealed=output/f"generation-{n}"
                receipt=seal_material_checkpoint(z,"s",sealed,report=out)
                verify_material_checkpoint(sealed,expected_sha256=receipt["sha256"])
                report["rounds"].append({"generation":n,"source":out["source"],"source_after":out["source_after"],
                    "attempts":out["attempts"],"practice":out["practice"],"evaluation":evaluation,
                    "selection":{k:v["reason"] for k,v in out["selection_reports"].items()},
                    "checkpoint_sha256":receipt["sha256"],
                    "material_bytes":sum(v["bytes"] for k,v in receipt["manifest"]["files"].items() if k.startswith("experts/"))})
                _write(output/"progress.json",{**report,"status":"IN_PROGRESS"})
                boundary=out["next_after_episode"]
                # Release owned references then reconstruct exact sealed state.
                for c in z.cores.values():
                    if isinstance(c,FullExpertCore):c.pool.trim([]);c.release_adapter()
                del z;current.close();gc.collect()
                current,z=restore_material_checkpoint(sealed,expected_sha256=receipt["sha256"],
                    runtime_db=root/f"runtime-{n+1}.sqlite",base_factory=base_cores)
                if _source(z,"s")!=out["source_after"]:raise ContractError("material restart source")
                # Staging dirs are redundant copies only; the verified material
                # snapshots retain every expert and both generation histories.
                shutil.rmtree(stage)
            if _source(p,"s")!=state:raise ContractError("material origin changed")
            report["source_after"]=_source(z,"s");report["restart_verified"]=True
            _write(output/"report.json",report)
            print(json.dumps({"status":"COMPLETED","arm":args.arm,"treatment":args.treatment,
                "source":state,"source_after":report["source_after"],"practice_sha256":hashes,
                "before":{k:{m:v["metrics"]["passed"] for m,v in modes.items()} for k,modes in before.items()},
                "rounds":[{**{k:v for k,v in row.items() if k!="evaluation"},
                    "evaluation":{k:{m:v["metrics"]["passed"] for m,v in modes.items()} for k,modes in row["evaluation"].items()}}
                    for row in report["rounds"]],"restart_verified":True},indent=2))
        finally:current.close()
    finally:origin.close();other.close()
    return 0

if __name__=="__main__":raise SystemExit(main())
