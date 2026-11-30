"""dev88: resume both dev86 lineages; compare fresh mutation and recombination."""
import argparse
import gc
import json
import random
from pathlib import Path
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.qwen3_fragments import MODEL_ID,REVISION,extract,FragmentStore,_hash,_write
from vibeweights.fragment_adapters import FrozenPrefix,FragmentCompetence
from vibeweights.fragment_multiport import MultiPortFragmentCore,MultiPortMemo,unpack_ports
from vibeweights.social_learning import SocialFragmentCore,SocialPopulation
from vibeweights.social_selection import _source,evaluate_selection
from vibeweights.blind_fragment import BlindFragmentCore,BlindNativePool,observe,spawn_variant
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

PINS={
    "recall_training":(15371461701,"ce740887876072111b91eae3dca5c3202281f2381f304bb7180544eae2da70d9","7f967255ff6f7938f024313ead48090b2b82f632ed9b2d43e185676f64ddb4b1"),
    "no_recall_training":(15370022788,"68c87e440398fac1c1f4b3cd8895097d01dd0dc6ca5f6b388e955f6741816fe2","3e3a9b730b9d3ec15e9d66a86770b2b751aa49d9f40aee7d3de795c1bbd55e76")}
ARMS=("recall_training","no_recall_training")
POLICY="composite-alternatives-v1"
BOUNDARY="continuous-practice-383"
N=192

def metrics(rows,pop):
    out=stats(rows,pop)
    out.update(next_child_evaluations=sum(bool({"u4","u5"}&set(r.get("evaluated_members",r["members"]))) for r in rows),
               next_child_positive=sum(r["verified"] and any(r["marginal"].get(k,0)>0 for k in ("u4","u5")) for r in rows),
               next_child_positive_solo=sum(any(r["isolated_activation"]["solo"].get(k,{}).get("utility",-2)>r["isolated_activation"]["empty"]["utility"] for k in ("u4","u5")) for r in rows))
    return out

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recall-artifact",type=Path,required=True)
    parser.add_argument("--no-recall-artifact",type=Path,required=True)
    parser.add_argument("--arm",choices=ARMS,required=True)
    parser.add_argument("--output",type=Path,required=True)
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
        if (meta["round"]!=86 or meta["arm"]!=arm or meta["model_id"]!=MODEL_ID or meta["revision"]!=REVISION
            or meta["experimental_only"] is not True or previous["status"]!="COMPLETED"
            or previous["arm"]!=arm or previous["reproduction"]["status"]!="NO_ELIGIBLE_REQUEST"
            or set(meta["branches"])!={"control"}):
            raise ContractError("variant checkpoint metadata")
        state=meta["branches"]["control"]
        if (state!=previous["control"]["source_after"] or state["episode_count"]!=2244
            or state["population_sha256"]!=ORIGIN_POPULATION):
            raise ContractError("variant exact source metadata")
        for name,pin in PIN.items():
            raw=files["original/"+name]
            if digest(raw)!=pin:raise ContractError("variant original member pin")
            dest=artifacts/name;dest.parent.mkdir(parents=True,exist_ok=True)
            if dest.exists():
                if dest.read_bytes()!=raw:raise ContractError("variant original mismatch")
            else:dest.write_bytes(raw)
        (root/f"{arm}-origin.sqlite").write_bytes(files["control.sqlite"])
        checkpoints[arm]=(state,previous,files["control.sqlite"],files["report.json"])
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
    del impulse,source;gc.collect()
    pool=BlindNativePool(FragmentStore(root/'fragments',device='cpu',max_tokens=128),separator=tok.eos_token_id)
    def pop(db,child_path=None):
        extra=[BlindFragmentCore(pool,artifacts/f'u{i}',evidence_store=db if i>=2 else None) for i in range(4)]
        if child_path is not None:extra.append(BlindFragmentCore(pool,child_path,evidence_store=db))
        return SocialPopulation(db,[*[MultiPortMemo(c) for c in cores],Distractor(),*extra],
            width=17,credit_policy='isolated-activation-v2',self_credit_policy='directional-v1',
            impulse_source_sha256=sha,reference_abi='signed-binary-multiport-v1',experimental_policy='blind-fragment-v1')
    origin=Cooperation(root/f"{args.arm}-origin.sqlite")
    other=Cooperation(root/f"{ARMS[1-ARMS.index(args.arm)]}-origin.sqlite")
    try:
        p=pop(origin);state=_source(p,"s")
        if state!=expected or _source(pop(other),"s")!=checkpoints[ARMS[1-ARMS.index(args.arm)]][0]:
            raise ContractError("lineage exact database state")
        blocked,parts,history0=history(origin);blocked2,parts2,history2=history(other)
        blocked|=blocked2
        for i in range(3):parts[i]|=parts2[i]
        if history0[:1476]!=history2[:1476] or history0[1859][0]!=BOUNDARY or history2[1859][0]!=BOUNDARY:
            raise ContractError("lineage common ancestor")
        suites={
            "replay":held_suite([cases(g) for g in REPLAY_TEXTS],replay_hv,seed=19100,oracle_id="blind-replay-held-v1"),
            "continuous":held_suite([cases(g) for g in TEXTS],hv,seed=84000,oracle_id="continuous-held-v1"),
            "lineage":held_suite([cases(g) for g in NEW_TEXTS],fresh_hv,seed=86000,oracle_id="lineage-held-v1"),
            "fresh":held_suite([cases(g) for g in VARIANT_TEXTS],variant_hv,seed=88000,oracle_id="variant-held-v1")}
        for i in range(3):
            old_tokens=parts[i]|{x for x,_ in cases(list(FINAL_TEXTS[i])+list(SELECT_TEXTS[i])+list(REPLAY_TEXTS[i])+list(TEXTS[i])+list(NEW_TEXTS[i]))}
            new_tokens={x for x,_ in cases(VARIANT_TEXTS[i])}
            if len(new_tokens)!=16 or new_tokens&old_tokens:raise ContractError("lineage new text overlap")
        old_instructions={tokens(v) for table in (TRAIN_INSTRUCTIONS,FINAL_INSTRUCTIONS,SELECT_INSTRUCTIONS,REPLAY_INSTRUCTIONS,INSTRUCTIONS,NEW_INSTRUCTIONS) for group in table for v in group}
        new_instructions={tokens(v) for group in VARIANT_INSTRUCTIONS for v in group}
        if len(new_instructions)!=28 or new_instructions&old_instructions:raise ContractError("lineage instruction overlap")
        held={_hash(list(c["payload"])) for suite in suites.values() for c in suite}
        if len(held)!=224 or held&blocked:raise ContractError("lineage holdout overlap")
        old=datasets()["relation"];clean,shift=fresh()
        usage=[cases(SENT_USAGE+NEW_SENT),cases(FORM_USAGE+NEW_FORM),cases(old[2]+clean["relation"]+shift["relation"])]
        practice=schedule(usage,blocked|held,88001,2*N)
        hashes=[_hash(list(task(g,e)[0])) for g,e,_ in practice]
        if len(set(hashes))!=2*N or set(hashes)&(blocked|held):raise ContractError("lineage practice overlap")
        recall=args.arm=="recall_training"
        def frozen(db,suite,label,use_recall,child_path=None):
            live=_source(pop(db,child_path),"s");copy=Cooperation()
            try:
                db.db.backup(copy.db);q=pop(copy,child_path);rows=[]
                for i,c in enumerate(suite):
                    rows.append(q.run("s",f"{label}-{i}",c["impulse"],c["payload"],c["oracle"],
                        oracle_id=c["oracle_id"],seed=c["seed"],learn=False,recall=use_recall,proposal_policy=POLICY))
                if _source(q,"s")["heads_sha256"]!=live["heads_sha256"] or any(r["updates"] for r in rows):
                    raise ContractError("lineage frozen learning")
                return {"metrics":metrics(rows,q),"cases":[
                    {"family":c["family"],"payload_sha256":_hash(list(c["payload"])),"verified":r["verified"],
                     "members":r["members"],"u3_marginal":r["marginal"].get("u3",0),
                     "u4_marginal":r["marginal"].get("u4",0),"u5_marginal":r["marginal"].get("u5",0),"core_calls":r["core_calls"]}
                    for c,r in zip(suite,rows)]}
            finally:
                copy.close()
                if _source(pop(db,child_path),"s")!=live:raise ContractError("lineage frozen source mutated")
        def evaluation(db,child_path=None):
            return {key:{mode:frozen(db,suites[key],label,use_recall,child_path)
                        for mode,use_recall in (("recall",True),("no_recall",False))}
                    for key,label in (("replay","replay-held"),("continuous","continuous-held"),("lineage","lineage-held"),("fresh","variant-held"))}
        def learn(q,begin,end):
            rows=[]
            for i,(g,e,seed) in enumerate(practice[begin:end],begin):
                payload,oracle=task(g,e)
                rows.append(q.run("s",f"variant-practice-{i}",tv[g][i%len(tv[g])],payload,oracle,
                    oracle_id="blind-use-v1",shots=int(i%2==0),empty_shots=int(i%2!=0),
                    shot_recall=True,cold_shots=True,seed=seed,recall=recall,
                    proposal_policy=POLICY,peer_credit_policy="counterfactual-shot-v1"))
            return metrics(rows,q)
        def assert_history(db,count):
            _,_,rows=history(db)
            if rows[:len(history0)]!=history0 or len(rows)!=len(history0)+count:
                raise ContractError("lineage append-only history")
        before=evaluation(origin)
        final=previous["control"]["evaluation"]
        for key,oldkey in (("replay","replay"),("continuous","continuous"),("lineage","fresh")):
            for mode in ("recall","no_recall"):
                expected_metrics=final[oldkey][mode]["metrics"];actual=before[key][mode]["metrics"]
                if any(actual[k]!=v for k,v in expected_metrics.items()):raise ContractError("variant dev86 frozen parity")
        report={"status":"COMPLETED","arm":args.arm,"source":state,"checkpoint_sha256":checkpoint_sha,
                "practice_sha256":hashes,"before":before,"boundary":BOUNDARY,"reproduction":{},"branches":{}}
        candidates={}
        # Mechanism-specific nomination, fixed before held results:
        # mutate the prior consolidation u3; recombine prior recombinant u2
        # with one compatible original blind candidate by neutral seeded lottery.
        for mode,child_id,parent_ids in (("mutation","u4",["u3"]),("recombination","u5",["u2"])):
            parents=[p.cores[k] for k in parent_ids]
            observations={k:observe(origin,"s",p.cores[k].id,p.cores[k].artifact_sha256,after_episode=BOUNDARY)
                          for k in (parent_ids if mode=="mutation" else ["u2","u0","u1"])}
            eligible=[]
            if mode=="recombination" and observations["u2"] is not None:
                a=parents[0]
                for k in ("u0","u1"):
                    b=p.cores[k]
                    if (observations[k] is not None and a.feature_mode==b.feature_mode
                        and any(not set(range(*x))&set(range(*y)) for x in a.m["plan"] for y in b.m["plan"])):
                        eligible.append(k)
                if eligible:parents.append(p.cores[random.Random(88004).choice(eligible)])
            ready=all(observations[k] is not None for k in parent_ids) and (mode=="mutation" or len(parents)==2)
            result={"status":"NO_ELIGIBLE_EXPERIENCE","parents":[v.id for v in parents],
                    "eligible_partners":eligible,"observations":{k:None if v is None else {
                        "distinct":len(v["sources"]),"positive_solo":v["positive_solo"],
                        "released_positive":v["released_positive"]} for k,v in observations.items()}}
            if ready:
                path=root/child_id
                m=spawn_variant(origin,"s",parents,path,id=child_id,seed=88005 if mode=="mutation" else 88006,
                                after_episode=BOUNDARY)
                if m is None:raise ContractError("variant nominated experience disappeared")
                if any(q["after"]["episode"]!=BOUNDARY for q in m["parents"]):
                    raise ContractError("variant missing generation boundary")
                result.update(status="STAGED_EXPERIMENTAL",manifest=m)
                candidates[mode]=(path,child_id)
            report["reproduction"][mode]=result
        if _source(p,"s")!=state:raise ContractError("variant staging changed live source")
        for name in ("control",*candidates):
            db=Cooperation(root/f"{name}.sqlite")
            try:
                origin.db.backup(db.db);z=pop(db)
                if _source(z,"s")!=state:raise ContractError("variant branch origin")
                added,child_id=candidates.get(name,(None,None))
                if added is not None:
                    heads=db.db.execute("SELECT * FROM social_heads_v1 ORDER BY owner,peer,revision").fetchall()
                    child=BlindFragmentCore(pool,added,evidence_store=db)
                    z=z.extend("s",[child],expected_sha=_hash(z.spec))
                    if db.db.execute("SELECT * FROM social_heads_v1 ORDER BY owner,peer,revision").fetchall()!=heads:
                        raise ContractError("variant admission changed old heads")
                    if any(z.identities[k]!=v for k,v in p.identities.items()):
                        raise ContractError("variant admission changed parents")
                outcome={"before_learning":_source(z,"s"),"phases":[]}
                for phase in range(2):
                    practice_metrics=learn(z,phase*N,(phase+1)*N);assert_history(db,(phase+1)*N)
                    outcome["phases"].append({"phase":phase+1,"practice":practice_metrics,
                        "evaluation":evaluation(db,added),"source_after":_source(z,"s")})
                if added is not None:
                    # Independent report only: no residency transition or deletion.
                    outcome["selection"]=evaluate_selection(z,"s",child_id,suites["fresh"],
                        dependencies_clear=False,proposal_policy=POLICY,recall=recall)
                outcome["source_after"]=_source(z,"s");report["branches"][name]=outcome
            finally:db.close()
        # Paired pass/regression counts against the matched unchanged-population
        # control, not a claim that the child alone caused all head differences.
        control=report["branches"]["control"]["phases"][-1]["evaluation"]
        for name in candidates:
            out=report["branches"][name];out["paired_final"]={}
            for suite,modes in out["phases"][-1]["evaluation"].items():
                out["paired_final"][suite]={}
                for mode,row in modes.items():
                    a=control[suite][mode]["cases"];b=row["cases"]
                    if [v["payload_sha256"] for v in a]!=[v["payload_sha256"] for v in b]:
                        raise ContractError("variant paired held mismatch")
                    out["paired_final"][suite][mode]={"gains":sum(not x["verified"] and y["verified"] for x,y in zip(a,b)),
                        "losses":sum(x["verified"] and not y["verified"] for x,y in zip(a,b))}
        if _source(p,"s")!=state or evaluation(origin)!=before:
            raise ContractError("lineage frozen origin changed")
        _write(root/"report.json",report)
    finally:
        origin.close();other.close()
    members={f"original/{name}":(artifacts/name).read_bytes() for name in PIN}
    members.update({"predecessor/report.json":previous_bytes,"start.sqlite":start_bytes,
                    "report.json":(root/"report.json").read_bytes()})
    for name in report["branches"]:
        members[f"{name}.sqlite"]=(root/f"{name}.sqlite").read_bytes()
    for path,child_id in candidates.values():
        for filename in ("manifest.json","adapter.safetensors"):
            members[f"{child_id}/{filename}"]=(path/filename).read_bytes()
    metadata={"round":88,"arm":args.arm,"predecessor_checkpoint_sha256":checkpoint_sha,
              "model_id":MODEL_ID,"revision":REVISION,"experimental_only":True,
              "branches":{name:v["source_after"] for name,v in report["branches"].items()}}
    sha=write_checkpoint(root/"checkpoint.zip",members,metadata)
    m,loaded=read_checkpoint(root/"checkpoint.zip",expected_sha256=sha)
    if loaded!=members or m["metadata"]!=metadata:raise ContractError("lineage checkpoint parity")
    _write(root/"checkpoint-receipt.json",{"sha256":sha,"manifest":m})
    def compact(v):return {key:{mode:row["metrics"] for mode,row in modes.items()} for key,modes in v.items()}
    print(json.dumps({"status":report["status"],"arm":args.arm,"checkpoint_sha256":sha,"source":state,
        "before":compact(before),"reproduction":{k:{x:y for x,y in v.items() if x!="manifest"} for k,v in report["reproduction"].items()},
        "branches":{name:{"phases":[{"phase":v["phase"],"practice":v["practice"],"evaluation":compact(v["evaluation"])}
            for v in out["phases"]],"source_after":out["source_after"],"paired_final":out.get("paired_final"),
            "selection":{k:v for k,v in out.get("selection",{}).items() if k in ("reason","proposed","metrics","families")}}
            for name,out in report["branches"].items()}},indent=2))
    return 0

if __name__=="__main__":raise SystemExit(main())
