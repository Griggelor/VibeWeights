"""Resume both dev84 lineages; bounded real reproduction and matched learning."""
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
from vibeweights.social_selection import _source
from vibeweights.blind_fragment import BlindFragmentCore,BlindNativePool
from vibeweights.latent_impulse import LatentImpulse
from vibeweights.consolidation_replacement import audit_replacement
from vibeweights.coalition_consolidation import request_group,stage_consolidation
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

ARTIFACT=15356469257
OUTER_SHA="597048f08b74fe9497e072aed0dd74e7d9e057913c15640a3b77c37d11ba108a"
CHECKPOINT_SHA="efd9f63a5e74efb0117b8b3040ca1691a20e6792800fd9081dfdee984a3c0835"
ARMS=("recall_training","no_recall_training")
POLICY="composite-alternatives-v1"
BOUNDARY="replay-practice-191"
N=192

def metrics(rows,pop):
    out=stats(rows,pop)
    out.update(next_child_evaluations=sum("u4" in r.get("evaluated_members",r["members"]) for r in rows),
               next_child_positive=sum(r["verified"] and r["marginal"].get("u4",0)>0 for r in rows))
    return out

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--artifact",type=Path,required=True)
    parser.add_argument("--arm",choices=ARMS,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args();root=args.output.resolve();root.mkdir(parents=True,exist_ok=False)
    outer=read_exact_zip(args.artifact,expected_sha256=OUTER_SHA,
        members={"checkpoint.zip","checkpoint-receipt.json","report.json"})
    transport=root/"source-checkpoint.zip";transport.write_bytes(outer["checkpoint.zip"])
    manifest,files=read_checkpoint(transport,expected_sha256=CHECKPOINT_SHA)
    receipt=json.loads(outer["checkpoint-receipt.json"])
    if receipt!={"sha256":CHECKPOINT_SHA,"manifest":manifest} or files["report.json"]!=outer["report.json"]:
        raise ContractError("lineage checkpoint receipt")
    meta=manifest["metadata"];previous=json.loads(files["report.json"])
    if (meta["round"]!=84 or meta["model_id"]!=MODEL_ID or meta["revision"]!=REVISION
        or meta["experimental_only"] is not True or previous["status"]!="COMPLETED"
        or set(meta["branches"])!=set(ARMS)):
        raise ContractError("lineage checkpoint metadata")
    artifacts=root/"original"
    for name,pin in PIN.items():
        raw=files["original/"+name]
        if digest(raw)!=pin:raise ContractError("lineage original member pin")
        path=artifacts/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)
    prior=json.loads((artifacts/"report.json").read_text())
    for arm in ARMS:
        state=meta["branches"][arm]
        if (state!=previous["arms"][arm]["source_after"] or state["episode_count"]!=1860
            or state["population_sha256"]!=ORIGIN_POPULATION):
            raise ContractError("lineage source branch metadata")
        (root/f"{arm}-origin.sqlite").write_bytes(files[f"{arm}.sqlite"])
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
        if state!=meta["branches"][args.arm] or _source(pop(other),"s")!=meta["branches"][ARMS[1-ARMS.index(args.arm)]]:
            raise ContractError("lineage exact database state")
        blocked,parts,history0=history(origin);blocked2,parts2,history2=history(other)
        blocked|=blocked2
        for i in range(3):parts[i]|=parts2[i]
        if history0[:1476]!=history2[:1476] or history0[1475][0]!=BOUNDARY:
            raise ContractError("lineage common ancestor")
        suites={
            "replay":held_suite([cases(g) for g in REPLAY_TEXTS],replay_hv,seed=19100,oracle_id="blind-replay-held-v1"),
            "continuous":held_suite([cases(g) for g in TEXTS],hv,seed=84000,oracle_id="continuous-held-v1"),
            "fresh":held_suite([cases(g) for g in NEW_TEXTS],fresh_hv,seed=86000,oracle_id="lineage-held-v1")}
        for i in range(3):
            old_tokens=parts[i]|{x for x,_ in cases(list(FINAL_TEXTS[i])+list(SELECT_TEXTS[i])+list(REPLAY_TEXTS[i])+list(TEXTS[i]))}
            new_tokens={x for x,_ in cases(NEW_TEXTS[i])}
            if len(new_tokens)!=16 or new_tokens&old_tokens:raise ContractError("lineage new text overlap")
        old_instructions={tokens(v) for table in (TRAIN_INSTRUCTIONS,FINAL_INSTRUCTIONS,SELECT_INSTRUCTIONS,REPLAY_INSTRUCTIONS,INSTRUCTIONS) for group in table for v in group}
        new_instructions={tokens(v) for group in NEW_INSTRUCTIONS for v in group}
        if len(new_instructions)!=28 or new_instructions&old_instructions:raise ContractError("lineage instruction overlap")
        held={_hash(list(c["payload"])) for suite in suites.values() for c in suite}
        if len(held)!=168 or held&blocked:raise ContractError("lineage holdout overlap")
        old=datasets()["relation"];clean,shift=fresh()
        usage=[cases(SENT_USAGE+NEW_SENT),cases(FORM_USAGE+NEW_FORM),cases(old[2]+clean["relation"]+shift["relation"])]
        practice=schedule(usage,blocked|held,86001,2*N)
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
                     "u4_marginal":r["marginal"].get("u4",0),"core_calls":r["core_calls"]}
                    for c,r in zip(suite,rows)]}
            finally:
                copy.close()
                if _source(pop(db,child_path),"s")!=live:raise ContractError("lineage frozen source mutated")
        def evaluation(db,child_path=None):
            return {key:{mode:frozen(db,suites[key],label,use_recall,child_path)
                        for mode,use_recall in (("recall",True),("no_recall",False))}
                    for key,label in (("replay","replay-held"),("continuous","continuous-held"),("fresh","lineage-held"))}
        def learn(q,begin,end):
            rows=[]
            for i,(g,e,seed) in enumerate(practice[begin:end],begin):
                payload,oracle=task(g,e)
                rows.append(q.run("s",f"lineage-practice-{i}",tv[g][i%len(tv[g])],payload,oracle,
                    oracle_id="blind-use-v1",shots=int(i%2==0),empty_shots=int(i%2!=0),
                    shot_recall=True,cold_shots=True,seed=seed,recall=recall,
                    proposal_policy=POLICY,peer_credit_policy="counterfactual-shot-v1"))
            return metrics(rows,q)
        def assert_history(db,count):
            _,_,rows=history(db)
            if rows[:len(history0)]!=history0 or len(rows)!=len(history0)+count:
                raise ContractError("lineage append-only history")
        before=evaluation(origin)
        final=previous["arms"][args.arm]["phases"][-1]["evaluation"]
        for key,oldkey in (("replay","retention"),("continuous","fresh")):
            for mode in ("recall","no_recall"):
                expected=final[oldkey][mode]["metrics"];actual=before[key][mode]["metrics"]
                if any(actual[k]!=v for k,v in expected.items()):raise ContractError("lineage dev84 frozen parity")
        report={"status":"COMPLETED","arm":args.arm,"source":state,"checkpoint_sha256":CHECKPOINT_SHA,
                "practice_sha256":hashes,"before":before,"boundary":BOUNDARY}
        pre=Cooperation(root/"prebirth.sqlite")
        try:
            origin.db.backup(pre.db);q=pop(pre)
            report["prebirth_practice"]=learn(q,0,N);assert_history(pre,N)
            pre_state=_source(q,"s");report["prebirth_source"]=pre_state
            # One request per previously evolved fragment. No task labels,
            # holdout performance or central competence ranking.
            requests=[]
            for owner in ("u2","u3"):
                proof=request_group(pre,"s",owner,oracle_id="blind-use-v1",seed=86003,after_episode=BOUNDARY)
                if proof is not None:requests.append(proof)
            report["reproduction"]={"status":"NO_ELIGIBLE_REQUEST","eligible_requests":len(requests)}
            child_path=None
            if requests:
                proof=random.Random(86004).choice(requests)
                result=stage_consolidation(pre,pool,proof,root/"u4",id="u4",
                    plan=[[0,8],[8,16]],seed=86005,feature_mode="segment-mean-last-v1")
                report["reproduction"]={"status":result["status"],"eligible_requests":len(requests),
                    "proof":proof,"fit":result["report"],"manifest":result["manifest"]}
                if result["manifest"] is not None:child_path=root/"u4"
            # Both postbirth copies start from the same prebirth state.
            # Candidate admission changes only grown's population revision.
            report["prebirth_evaluation"]=evaluation(pre)
            for name in (("control","grown") if child_path is not None else ("control",)):
                db=Cooperation(root/f"{name}.sqlite")
                try:
                    pre.db.backup(db.db);z=pop(db)
                    if _source(z,"s")!=pre_state:raise ContractError("lineage postbirth origin")
                    added=child_path if name=="grown" else None
                    if added is not None:
                        heads=db.db.execute("SELECT * FROM social_heads_v1 ORDER BY owner,peer,revision").fetchall()
                        child=BlindFragmentCore(pool,added,evidence_store=db)
                        z=z.extend("s",[child],expected_sha=_hash(z.spec))
                        if db.db.execute("SELECT * FROM social_heads_v1 ORDER BY owner,peer,revision").fetchall()!=heads:
                            raise ContractError("lineage birth changed old heads")
                    initial=_source(z,"s")
                    outcome={"before_learning":initial,"practice":learn(z,N,2*N)}
                    assert_history(db,2*N)
                    outcome["evaluation"]=evaluation(db,added)
                    if added is not None:
                        parents=[v["owner"] for v in report["reproduction"]["proof"]["parents"]]
                        outcome["replacement"]=audit_replacement(z,"s","u4",parents,suites["fresh"],proposal_policy=POLICY,recall=recall)
                    outcome["source_after"]=_source(z,"s");report[name]=outcome
                finally:db.close()
            if _source(q,"s")!=pre_state:raise ContractError("lineage prebirth state changed")
        finally:pre.close()
        if _source(p,"s")!=state or evaluation(origin)!=before:
            raise ContractError("lineage frozen origin changed")
        _write(root/"report.json",report)
    finally:
        origin.close();other.close()
    members={f"original/{name}":(artifacts/name).read_bytes() for name in PIN}
    members.update({"predecessor/report.json":files["report.json"],
                    "start.sqlite":files[f"{args.arm}.sqlite"],
                    "prebirth.sqlite":(root/"prebirth.sqlite").read_bytes(),
                    "control.sqlite":(root/"control.sqlite").read_bytes(),
                    "report.json":(root/"report.json").read_bytes()})
    if "grown" in report:
        members.update({"grown.sqlite":(root/"grown.sqlite").read_bytes(),
                        "u4/manifest.json":(root/"u4/manifest.json").read_bytes(),
                        "u4/adapter.safetensors":(root/"u4/adapter.safetensors").read_bytes()})
    metadata={"round":86,"arm":args.arm,"predecessor_checkpoint_sha256":CHECKPOINT_SHA,
              "model_id":MODEL_ID,"revision":REVISION,"experimental_only":True,
              "branches":{name:report[name]["source_after"] for name in ("control","grown") if name in report}}
    sha=write_checkpoint(root/"checkpoint.zip",members,metadata)
    m,loaded=read_checkpoint(root/"checkpoint.zip",expected_sha256=sha)
    if loaded!=members or m["metadata"]!=metadata:raise ContractError("lineage checkpoint parity")
    _write(root/"checkpoint-receipt.json",{"sha256":sha,"manifest":m})
    def compact(v):return {key:{mode:row["metrics"] for mode,row in modes.items()} for key,modes in v.items()}
    print(json.dumps({"status":report["status"],"arm":args.arm,"checkpoint_sha256":sha,"source":state,
        "before":compact(before),"prebirth_practice":report["prebirth_practice"],
        "prebirth":compact(report["prebirth_evaluation"]),
        "reproduction":{k:v for k,v in report["reproduction"].items() if k not in ("proof","manifest")},
        "branches":{name:{"practice":report[name]["practice"],"evaluation":compact(report[name]["evaluation"]),
            "source_after":report[name]["source_after"],"replacement":report[name].get("replacement",{}).get("reason")}
            for name in metadata["branches"]}},indent=2))
    return 0

if __name__=="__main__":raise SystemExit(main())
