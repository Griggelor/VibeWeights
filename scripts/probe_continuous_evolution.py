"""dev84: actual dev83 continuation, matched two-phase learning and frozen controls."""
import argparse
import gc
import json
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
from vibeweights.evolution_checkpoint import read_exact_zip,write_checkpoint,read_checkpoint
from probe_preserved_evolution import restore,schedule,stats,ORIGIN_POPULATION,PIN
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

DEV83_ARTIFACT=15352894164
DEV83_SHA="f29132ca70a7e09979597c87c0ea830c6c4207108da88e7d2d648e5232ee18dc"
POLICY="composite-alternatives-v1"
PHASES=2
CASES_PER_PHASE=192

def history(db):
    payloads=set();parts=[set() for _ in range(3)];receipts=[]
    for ep,sha,raw,receipt_sha in db.db.execute(
        "SELECT episode,spec_sha,receipt,receipt_sha FROM social_episodes_v1 WHERE session=? ORDER BY rowid",("s",)):
        r=json.loads(raw)
        if _hash(r)!=receipt_sha or r["session"]!="s" or r["episode"]!=ep or r["spec_sha256"]!=sha:
            raise ContractError("continuation history integrity")
        receipts.append([ep,receipt_sha]);payloads.add(_hash(r["payload"]))
        for i,part in enumerate(unpack_ports(r["payload"],3)):parts[i].add(part)
    return payloads,parts,receipts

def held_suite(cases,impulses,*,seed,oracle_id):
    per=[[[x for x in group if x[1]==y] for y in (0,1)] for group in cases]
    if any(len(part)!=8 for group in per for part in group):raise ContractError("held label balance")
    out=[]
    for g in range(7):
        for i in range(8):
            examples=[per[j][(i>>j)&1][(i+g*(j+1))%8] for j in range(3)]
            payload,oracle=task(g,examples)
            out.append({"family":f"g{g}","impulse":impulses[g][i//2],"payload":payload,
                        "oracle":oracle,"oracle_id":oracle_id,"seed":seed+8*g+i})
    if len({_hash(list(c["payload"])) for c in out})!=56:raise ContractError("held full payload uniqueness")
    return out

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--origin",type=Path,required=True)
    parser.add_argument("--replay",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args();root=args.output.resolve();root.mkdir(parents=True,exist_ok=False)
    artifacts=root/"original";restore(args.origin,artifacts)
    prior=json.loads((artifacts/"report.json").read_text())
    replay_files=read_exact_zip(args.replay,expected_sha256=DEV83_SHA,
        members={"report.json","baseline.sqlite","composite.sqlite","origin-copy.sqlite"})
    replay=json.loads(replay_files["report.json"])
    if (replay["status"]!="COMPLETED" or replay["artifact_id"]!=15329653108
        or replay["source"]["population_sha256"]!=ORIGIN_POPULATION
        or replay["source"]["episode_count"]!=1284
        or not replay["old_diagnostic"]["matches_historical_aggregate"]):
        raise ContractError("continuation replay origin")
    expected=replay["arms"]["composite"]["source_after"]
    if expected["episode_count"]!=1476 or expected["population_sha256"]!=ORIGIN_POPULATION:
        raise ContractError("continuation replay state")
    (root/"start.sqlite").write_bytes(replay_files["composite.sqlite"])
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
    del impulse,source;gc.collect()
    pool=BlindNativePool(FragmentStore(root/'fragments',device='cpu',max_tokens=128),separator=tok.eos_token_id)
    def pop(db):
        extra=[BlindFragmentCore(pool,artifacts/f'u{i}',evidence_store=db if i>=2 else None) for i in range(4)]
        return SocialPopulation(db,[*[MultiPortMemo(c) for c in cores],Distractor(),*extra],
            width=17,credit_policy='isolated-activation-v2',self_credit_policy='directional-v1',
            impulse_source_sha256=sha,reference_abi='signed-binary-multiport-v1',experimental_policy='blind-fragment-v1')
    origin=Cooperation(root/"start.sqlite")
    try:
        p=pop(origin);state=_source(p,"s")
        if state!=expected:raise ContractError("continuation exact state")
        blocked,parts,receipts=history(origin)
        old_suite=held_suite([cases(g) for g in REPLAY_TEXTS],replay_hv,
                             seed=19100,oracle_id="blind-replay-held-v1")
        new_cases=[cases(g) for g in TEXTS]
        for i in range(3):
            previous=parts[i]|{x for x,_ in cases(list(FINAL_TEXTS[i])+list(SELECT_TEXTS[i])+list(REPLAY_TEXTS[i]))}
            fresh_tokens={x for x,_ in new_cases[i]}
            if len(fresh_tokens)!=16 or sum(y for _,y in new_cases[i])!=8 or fresh_tokens&previous:
                raise ContractError("continuation fresh text overlap")
        new_instructions={tokens(v) for group in INSTRUCTIONS for v in group}
        previous_instructions={tokens(v) for table in (TRAIN_INSTRUCTIONS,FINAL_INSTRUCTIONS,SELECT_INSTRUCTIONS,REPLAY_INSTRUCTIONS)
                               for group in table for v in group}
        if len(new_instructions)!=28 or new_instructions&previous_instructions:
            raise ContractError("continuation fresh instruction overlap")
        fresh_suite=held_suite(new_cases,hv,seed=84000,oracle_id="continuous-held-v1")
        holdouts={_hash(list(c["payload"])) for c in old_suite+fresh_suite}
        if len(holdouts)!=112 or blocked&holdouts:raise ContractError("continuation held payload overlap")
        old=datasets()["relation"];clean,shift=fresh()
        usage=[cases(SENT_USAGE+NEW_SENT),cases(FORM_USAGE+NEW_FORM),cases(old[2]+clean["relation"]+shift["relation"])]
        practice=schedule(usage,blocked|holdouts,84001,PHASES*CASES_PER_PHASE)
        practice_hashes=[_hash(list(task(g,e)[0])) for g,e,_ in practice]
        if len(set(practice_hashes))!=len(practice) or set(practice_hashes)&(blocked|holdouts):
            raise ContractError("continuation practice overlap")

        def frozen(db,suite,recall,label):
            live=_source(pop(db),"s")
            copy=Cooperation()
            try:
                db.db.backup(copy.db);q=pop(copy);rows=[]
                for i,c in enumerate(suite):
                    rows.append(q.run("s",f"{label}-{i}",c["impulse"],c["payload"],c["oracle"],
                        oracle_id=c["oracle_id"],seed=c["seed"],learn=False,recall=recall,proposal_policy=POLICY))
                if _source(q,"s")["heads_sha256"]!=live["heads_sha256"] or any(r["updates"] for r in rows):
                    raise ContractError("continuation frozen evaluation learned")
                return {"metrics":stats(rows,q),"cases":[
                    {"family":c["family"],"payload_sha256":_hash(list(c["payload"])),"verified":r["verified"],
                     "members":r["members"],"child_marginal":r["marginal"].get("u3",0),"core_calls":r["core_calls"]}
                    for c,r in zip(suite,rows)]}
            finally:
                copy.close()
                if _source(pop(db),"s")!=live:raise ContractError("continuation live state changed during evaluation")

        def evaluation(db):
            return {suite_name:{mode:frozen(db,suite,recall,label)
                    for mode,recall in (("recall",True),("no_recall",False))}
                    for suite_name,suite,label in (("retention",old_suite,"replay-held"),("fresh",fresh_suite,"continuous-held"))}

        before=evaluation(origin)
        for mode,metric in (("recall","after"),("no_recall","no_recall")):
            if before["retention"][mode]["metrics"]!=replay["arms"]["composite"][metric]["metrics"]:
                raise ContractError("continuation dev83 frozen parity")
        report={"status":"COMPLETED","source":state,"source_artifact":DEV83_ARTIFACT,"source_archive_sha256":DEV83_SHA,
                "practice_cases":len(practice),"practice_payload_sha256":practice_hashes,
                "holdout_cases":len(holdouts),"before":before,"arms":{}}
        for arm,recall in (("recall_training",True),("no_recall_training",False)):
            db=Cooperation(root/f"{arm}.sqlite")
            try:
                origin.db.backup(db.db);q=pop(db)
                if _source(q,"s")!=state:raise ContractError("continuation arm origin")
                phases=[]
                for phase in range(PHASES):
                    rows=[]
                    for i,(g,e,seed) in enumerate(practice[phase*CASES_PER_PHASE:(phase+1)*CASES_PER_PHASE],phase*CASES_PER_PHASE):
                        payload,oracle=task(g,e)
                        rows.append(q.run("s",f"continuous-practice-{i}",tv[g][i%len(tv[g])],payload,oracle,
                            oracle_id="blind-use-v1",shots=int(i%2==0),empty_shots=int(i%2!=0),
                            shot_recall=True,cold_shots=True,seed=seed,recall=recall,
                            proposal_policy=POLICY,peer_credit_policy="counterfactual-shot-v1"))
                    snapshot=_source(q,"s");_,_,now=history(db)
                    if now[:len(receipts)]!=receipts or len(now)!=len(receipts)+(phase+1)*CASES_PER_PHASE:
                        raise ContractError("continuation append-only history")
                    phases.append({"phase":phase+1,"practice":stats(rows,q),"source_after":snapshot,
                                   "evaluation":evaluation(db)})
                audit=audit_replacement(q,"s","u3",[v["owner"] for v in prior["candidates"]["u3"]["parents"]],
                                        fresh_suite,proposal_policy=POLICY,recall=recall)
                report["arms"][arm]={"phases":phases,"replacement":audit,"source_after":_source(q,"s")}
            finally:db.close()
        if _source(p,"s")!=state or evaluation(origin)!=before:
            raise ContractError("continuation frozen control changed")
        _write(root/"report.json",report)
    finally:origin.close()
    members={f"original/{name}":(artifacts/name).read_bytes() for name in PIN}
    members.update({"predecessor/report.json":replay_files["report.json"],
                    "predecessor/composite.sqlite":replay_files["composite.sqlite"],
                    "report.json":(root/"report.json").read_bytes(),
                    "start.sqlite":(root/"start.sqlite").read_bytes(),
                    "recall_training.sqlite":(root/"recall_training.sqlite").read_bytes(),
                    "no_recall_training.sqlite":(root/"no_recall_training.sqlite").read_bytes()})
    metadata={"round":84,"source_artifact":DEV83_ARTIFACT,"source_archive_sha256":DEV83_SHA,
              "source":state,"branches":{k:v["source_after"] for k,v in report["arms"].items()},
              "model_id":MODEL_ID,"revision":REVISION,"experimental_only":True}
    sha=write_checkpoint(root/"checkpoint.zip",members,metadata)
    manifest,loaded=read_checkpoint(root/"checkpoint.zip",expected_sha256=sha)
    if loaded!=members or manifest["metadata"]!=metadata:raise ContractError("continuation checkpoint roundtrip")
    _write(root/"checkpoint-receipt.json",{"sha256":sha,"manifest":manifest})
    print(json.dumps({"status":report["status"],"source":state,"checkpoint_sha256":sha,
        "before":{s:{m:v["metrics"] for m,v in modes.items()} for s,modes in before.items()},
        "arms":{arm:{"phases":[{"phase":v["phase"],"practice":v["practice"],
            "evaluation":{s:{m:q["metrics"] for m,q in modes.items()} for s,modes in v["evaluation"].items()}}
            for v in data["phases"]],"replacement":data["replacement"]["reason"],"source_after":data["source_after"]}
            for arm,data in report["arms"].items()}},indent=2))
    return 0

if __name__=="__main__":raise SystemExit(main())
