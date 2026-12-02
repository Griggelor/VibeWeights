"""dev102: one Olmicro expert added to each exact dev98 constructed lineage."""
import argparse
import gc
import json
import random
import zipfile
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
from vibeweights.looped_wsp import LoopedParityCore
from vibeweights.looped_wsp_social import LoopedPortCore
from vibeweights.olmicro_social import ExactTokenTransport,OlmicroPortCore,stage_olmicro,MATERIAL_SHA
from vibeweights.olmicro_native import NativeOlmicroPrefix
from vibeweights.cold_exposure import HETEROGENEOUS_POLICY
from olmicro_population_fixtures import TEXTS as FRESH_TEXTS,PHRASES as FRESH_PHRASES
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
    parser.add_argument("--recall-wsp",type=Path,required=True)
    parser.add_argument("--no-recall-wsp",type=Path,required=True)
    parser.add_argument("--olmicro-data",type=Path,required=True)
    parser.add_argument("--wsp-pins",type=Path,required=True)
    parser.add_argument("--olmicro-pins",type=Path,required=True)
    parser.add_argument("--cold-policy",choices=("legacy","heterogeneous"),default="legacy")
    parser.add_argument("--dev102-artifact",type=Path)
    parser.add_argument("--dev102-evidence",type=Path)
    args=parser.parse_args()
    hetero=args.cold_policy=="heterogeneous"
    if (hetero and (args.dev102_artifact is None or args.dev102_evidence is None)
        or not hetero and (args.dev102_artifact is not None or args.dev102_evidence is not None)):
        parser.error("heterogeneous comparison requires exact dev102 evidence and original artifact")
    root=args.output.resolve();root.mkdir(parents=True,exist_ok=False)
    reference=None;reference_pin=None
    if hetero:
        # The prior run is a fixed comparator, not a selection or fitting source.
        evidence=json.loads(args.dev102_evidence.read_text())
        if evidence["run"]!=46736855669 or evidence["tested_head"]!="5d4cdeb7b05cfbe94f12cff26ff6788765ac9158":
            raise ContractError("heterogeneous exact comparator run")
        old=next(x["summary"] for x in evidence["reports"] if x["summary"]["arm"]==args.arm)
        artifact=next(x for x in evidence["artifacts"] if x["name"]=="olmicro-"+args.arm)
        if artifact["workflow_run"]["id"]!=evidence["run"] or artifact["workflow_run"]["head_sha"]!=evidence["tested_head"]:
            raise ContractError("heterogeneous exact comparator artifact")
        outer_sha=artifact["digest"].removeprefix("sha256:")
        inner_sha=old["checkpoint_sha256"]
        outer=read_exact_zip(args.dev102_artifact,expected_sha256=outer_sha,
            members={"checkpoint.zip","checkpoint-receipt.json","report.json"})
        old_path=root/"reference-dev102.zip";old_path.write_bytes(outer["checkpoint.zip"])
        manifest,files=read_checkpoint(old_path,expected_sha256=inner_sha)
        reference=json.loads(outer["report.json"]);meta=manifest["metadata"]
        if (json.loads(outer["checkpoint-receipt.json"])!={"sha256":inner_sha,"manifest":manifest}
            or files["report.json"]!=outer["report.json"] or meta["round"]!=102
            or meta["arm"]!=args.arm or meta["experimental_only"] is not True
            or reference["status"]!="COMPLETED" or reference["arm"]!=args.arm
            or meta["branches"]!={k:v["source_after"] for k,v in reference["branches"].items()}):
            raise ContractError("heterogeneous reference checkpoint")
        reference_pin={"run":evidence["run"],"artifact_id":artifact["id"],
                       "outer_sha256":outer_sha,"inner_sha256":inner_sha}
        del outer,files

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
    # Fresh evaluation phrasing uses the original frozen instruction encoder.
    def next_instruction(mask,k):
        return "Assess "+"; ".join(FRESH_PHRASES[k][1 if mask&(1<<i) else 0][i] for i in range(3))+"."
    next_tokens={(m,k):tokens(next_instruction(m,k)) for m in range(8) for k in range(4)}
    if len(set(next_tokens.values()))!=32 or set(next_tokens.values())&(old_instructions|set(new_instructions.values())):
        raise ContractError("Olmicro fresh instruction overlap")
    next_vectors={key:impulse.encode(v) for key,v in next_tokens.items()}
    del impulse,source;gc.collect()
    # Both original tokenizers, independently hash-bound by the actual dev101 test.
    source_tokenizer=root/"qwen-tokenizer.json"
    shutil.copyfile(snapshot/"tokenizer.json",source_tokenizer)
    if file_digest(source_tokenizer)!="c0382117ea329cdf097041132f6d735924b697924d6f6fc3945713e96ce87539":
        raise ContractError("Olmicro Qwen tokenizer pin")
    olpins=json.loads(args.olmicro_pins.read_text());olreceipt=json.loads((args.olmicro_data/"source-receipt.json").read_text())
    if olreceipt["revision"]!=olpins["revision"] or olreceipt["files"]!=olpins["files"]:
        raise ContractError("Olmicro exact data receipt")
    olkernel=NativeOlmicroPrefix.from_source(args.olmicro_data/"model",olreceipt,root/"olmicro-prefix.safetensors")
    if olkernel.sha256!=MATERIAL_SHA or olkernel.sha256!=olpins["reference_prefix_sha256"]:
        raise ContractError("Olmicro exact material")
    transport=ExactTokenTransport(source_tokenizer,args.olmicro_data/"model/tokenizer.json",source_sha256=transport_sha)
    stage_olmicro(olkernel,transport,root/"olmicro-expert",id="o0",count=3,seed=101001)
    olcore=OlmicroPortCore(olkernel,transport,root/"olmicro-expert")
    pool=BlindNativePool(FragmentStore(root/'fragments',device='cpu',max_tokens=128),separator=tok.eos_token_id)
    def base_cores(db,arm=args.arm):
        extra=[BlindFragmentCore(pool,artifacts/f'u{i}',evidence_store=db if i>=2 else None) for i in range(4)]
        extra.append(BlindFragmentCore(pool,root/arm/"u4",evidence_store=db))
        return [*[MultiPortMemo(c) for c in cores],Distractor(),*extra]
    def pop(db,arm=args.arm,*,constructed=False,olmicro=False,restored_kernel=None,adapter=None):
        base=base_cores(db,arm)
        if constructed:base.append(LoopedPortCore(CHILD,restored_kernel or kernel,count=3,alphabet=alphabet,transport_sha256=transport_sha))
        if olmicro:base.append(adapter or olcore)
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

        # Historical dev98 schedule above is reconstructed from the exact
        # dev95 states before continuing. It is not repeated as learning.
        old_hashes=hashes;old_mixed=suites["mixed"]
        wsp_pins=json.loads(args.wsp_pins.read_text())["artifacts"];prior98={}
        for arm,path in zip(ARMS,(args.recall_wsp,args.no_recall_wsp)):
            pin=next(v for v in wsp_pins if v["name"]=="dev98-"+arm.replace("_","-")+".zip")
            outer=read_exact_zip(path,expected_sha256=pin["outer_sha256"],
                members={"checkpoint.zip","checkpoint-receipt.json","report.json"})
            archive=root/f"{arm}-dev98.zip";archive.write_bytes(outer["checkpoint.zip"])
            meta,files=read_checkpoint(archive,expected_sha256=pin["inner_sha256"])
            r=json.loads(outer["report.json"]);m=meta["metadata"]
            if (json.loads(outer["checkpoint-receipt.json"])!={"sha256":pin["inner_sha256"],"manifest":meta}
                or files["report.json"]!=outer["report.json"] or m["round"]!=98 or m["arm"]!=arm
                or m["experimental_only"] is not True or m["revision"]!=REVISION or m["model_id"]!=MODEL_ID
                or m["constructed"]!=kernel.provenance or r["status"]!="COMPLETED"
                or r["practice_sha256"]!=old_hashes or r["held_sha256"]!=[_hash(list(c["payload"])) for c in old_mixed]
                or m["branches"]!={k:v["source_after"] for k,v in r["branches"].items()}):
                raise ContractError("Olmicro exact dev98 checkpoint")
            for name in PIN:
                if files["original/"+name]!=(artifacts/name).read_bytes():raise ContractError("Olmicro original member")
            for name in ("manifest.json","adapter.safetensors"):
                if files["u4/"+name]!=(root/arm/"u4"/name).read_bytes():raise ContractError("Olmicro u4 identity")
            for name in ("LICENSE","weights/networks/parity.json","weights/networks/parity.npz"):
                if files["constructed/"+name]!=(args.wsp_source/name).read_bytes():raise ContractError("Olmicro original WSP bytes")
            if files["origin.sqlite"]!=controls[arm][2]:raise ContractError("Olmicro origin bytes")
            for label in ("control","constructed"):
                target=root/f"{arm}-dev98-{label}.sqlite";target.write_bytes(files[label+".sqlite"])
                db=Cooperation(target)
                try:
                    z=pop(db,arm=arm,constructed=label=="constructed")
                    if _source(z,"s")!=m["branches"][label] or m["branches"][label]["episode_count"]!=3044:
                        raise ContractError("Olmicro exact dev98 population")
                    b,ps,hist=history(db)
                    if len(hist)!=3044:raise ContractError("Olmicro history size")
                    blocked|=b
                    for i in range(3):parts[i]|=ps[i]
                finally:db.close()
            prior98[arm]=(pin,r,files["constructed.sqlite"])
        # New balanced tasks: eight mixtures including text-only, one shared
        # schedule. No previously held full payload can enter new practice.
        prior_held.update(_hash(list(c["payload"])) for c in old_mixed)
        if prior_held&blocked:raise ContractError("Olmicro prior holdout leakage")
        new_text=[cases(g) for g in FRESH_TEXTS]
        for i in range(3):
            new={x for x,_ in new_text[i]}
            old_text={x for x,_ in cases(list(FINAL_TEXTS[i])+list(SELECT_TEXTS[i])+list(REPLAY_TEXTS[i])+list(TEXTS[i])+list(NEW_TEXTS[i])+list(VARIANT_TEXTS[i])+list(RANDOM_TEXTS[i])+list(MATERIAL_TEXTS[i]))}
            if len(new)!=16 or new&(parts[i]|old_text|{x for x,_ in usage[i]}):
                raise ContractError("Olmicro fresh text split")
        rng2=random.Random(102001)
        def new_row(mask,labels,held,index):
            bank=new_text if held else usage
            ex=[]
            for i,y in enumerate(labels):
                if mask&(1<<i):
                    while True:
                        n=rng2.randrange(15,21) if held else rng2.randrange(4,10)
                        seq=tuple(rng2.randrange(2) for _ in range(n))
                        if sum(seq)%2==y:break
                    ex.append((tuple(alphabet[b] for b in seq),y))
                else:ex.append(rng2.choice([e for e in bank[i] if e[1]==y]))
            payload,oracle=task(6,ex)
            return {"family":f"mix-{mask}","impulse":next_vectors[mask,2+index%2 if held else index%2],
                    "payload":payload,"oracle":oracle,"oracle_id":"olmicro-held-v1" if held else "olmicro-practice-v1",
                    "seed":rng2.randrange(2**63)}
        used=blocked|prior_held
        fresh102=[]
        for mask in range(8):
            for i in range(8):
                labels=tuple((i>>j)&1 for j in range(3))
                for _ in range(1000):
                    c=new_row(mask,labels,True,i);key=_hash(list(c["payload"]))
                    if key not in used:used.add(key);fresh102.append(c);break
                else:raise ContractError("Olmicro fresh schedule exhausted")
        suites["fresh"]=fresh102
        practice102=[];order=[m for m in range(8) for _ in range(24)];rng2.shuffle(order)
        for i,m in enumerate(order):
            for _ in range(1000):
                c=new_row(m,tuple(rng2.randrange(2) for _ in range(3)),False,i);key=_hash(list(c["payload"]))
                if key not in used:used.add(key);practice102.append(c);break
            else:raise ContractError("Olmicro practice schedule exhausted")
        hashes102=[_hash(list(c["payload"])) for c in practice102]
        held102=[_hash(list(c["payload"])) for c in fresh102]
        if len(hashes102)!=192 or len(held102)!=64:raise ContractError("Olmicro schedule size")
        pin98,report98,origin98_bytes=prior98[args.arm]
        source98=Cooperation(root/f"{args.arm}-dev98-constructed.sqlite")
        try:
            startpop=pop(source98,constructed=True);startstate=_source(startpop,"s")
            _,_,start_history=history(source98)
            def summarize(rows,cases):
                result={"cases":len(rows),"passed":sum(r["verified"] for r in rows),
                        "core_calls":sum(r["core_calls"] for r in rows),"families":{}}
                for owner in ("w0","o0"):
                    result[owner]={"evaluated":0,"self_activated":0,"shots":0,"positive":0,"joint_positive":0}
                result["olmicro_wsp_joint_positive"]=0
                for r,c in zip(rows,cases):
                    f=result["families"].setdefault(c["family"],{"cases":0,"passed":0,"olmicro_positive":0})
                    f["cases"]+=1;f["passed"]+=int(r["verified"])
                    for owner in ("w0","o0"):
                        q=result[owner]
                        q["evaluated"]+=int(owner in r.get("evaluated_members",r["members"]))
                        q["self_activated"]+=int(owner in r["self_activated"])
                        q["shots"]+=int(owner in r["shot_ids"])
                        if r["verified"] and r["marginal"].get(owner,0)>0:
                            q["positive"]+=1
                            q["joint_positive"]+=int(any(k!=owner and v>0 for k,v in r["marginal"].items()))
                            if owner=="o0":f["olmicro_positive"]+=1
                    result["olmicro_wsp_joint_positive"]+=int(r["verified"] and r["marginal"].get("o0",0)>0 and r["marginal"].get("w0",0)>0)
                if hetero:
                    result["cold"]={"slots":sum(r.get("cold_shots",{}).get("slots",0) for r in rows),
                        "o0_requests":sum(any(v["owner"]=="o0" for v in r.get("cold_shots",{}).get("requests",[])) for r in rows),
                        "o0_grants":sum(r.get("cold_shots",{}).get("selected")=="o0" for r in rows),
                        "o0_positive_solo":sum(r.get("isolated_activation",{}).get("utility_delta",{}).get("o0",0)>1e-12 for r in rows),
                        "o0_negative_solo":sum(r.get("isolated_activation",{}).get("utility_delta",{}).get("o0",0)<-1e-12 for r in rows)}
                return result
            def evaluate(z,keys=("material","mixed","fresh")):
                before=_source(z,"s");result={}
                for key in keys:
                    result[key]={}
                    for mode,flag in (("recall",True),("no_recall",False)):
                        copy=Cooperation()
                        try:
                            z.db.backup(copy.db)
                            q=pop(copy,constructed=True,olmicro="o0" in z.cores,adapter=z.cores.get("o0"))
                            rows=[];work=empty()
                            for i,c in enumerate(suites[key]):
                                r=q.run("s",f"{key}-held-{i}",c["impulse"],c["payload"],c["oracle"],
                                    oracle_id=c["oracle_id"],seed=c["seed"],learn=False,recall=flag,proposal_policy=POLICY)
                                rows.append(r);_add(work,measure(q,r))
                            if _source(q,"s")["heads_sha256"]!=before["heads_sha256"] or any(r["updates"] for r in rows):
                                raise ContractError("Olmicro frozen heads changed")
                            result[key][mode]={"metrics":summarize(rows,suites[key]),"workload":work,"cases":[
                                {"payload_sha256":_hash(list(c["payload"])),"verified":r["verified"],"utility":r["utility"],
                                 "olmicro_positive":bool(r["verified"] and r["marginal"].get("o0",0)>0)}
                                for c,r in zip(suites[key],rows)]}
                        finally:copy.close()
                if _source(z,"s")!=before:raise ContractError("Olmicro frozen origin changed")
                return result
            before=evaluate(startpop)
            for key in ("material","mixed"):
                for mode in ("recall","no_recall"):
                    expected=report98["branches"]["constructed"]["final"][key][mode]
                    actual=before[key][mode]
                    if (actual["metrics"]["passed"]!=expected["metrics"]["passed"]
                        or [(r["payload_sha256"],r["verified"],r["utility"]) for r in actual["cases"]]
                        !=[(r["payload_sha256"],r["verified"],r["utility"]) for r in expected["cases"]]):
                        raise ContractError("Olmicro historical independent parity")
            print("Exact dev98 origin and both historical held suites verified",flush=True)
            report={"status":"COMPLETED","arm":args.arm,"source":startstate,"origin_pin":pin98,
                    "olmicro":olcore.m,"practice_sha256":hashes102,"held_sha256":held102,"before":before,"branches":{}}
            if hetero:
                if (reference["source"]!=startstate or reference["practice_sha256"]!=hashes102
                    or reference["held_sha256"]!=held102 or reference["olmicro"]!=olcore.m
                    or any(reference["before"][key][mode]["cases"]!=before[key][mode]["cases"]
                           for key in suites for mode in ("recall","no_recall"))):
                    raise ContractError("heterogeneous comparator origin/schedule parity")
                report.update(exposure_policy=HETEROGENEOUS_POLICY,reference=reference_pin,
                              reused_diagnostic_holdout=True)
            # Matched new learning; no semantic admission gate, no fitting
            # or selecting random readouts by held performance.
            for label in ("control","olmicro"):
                db=Cooperation(root/f"result-{label}.sqlite")
                try:
                    source98.db.backup(db.db);z=pop(db,constructed=True)
                    if label=="olmicro":
                        heads=_source(z,"s")["heads_sha256"];z=z.extend("s",[olcore],expected_sha=_hash(z.spec))
                        if _source(z,"s")["heads_sha256"]!=heads or db.db.execute(
                            "SELECT COUNT(*) FROM social_heads_v1 WHERE owner='o0' OR peer='o0'").fetchone()[0]:
                            raise ContractError("Olmicro neutral admission")
                    rows=[]
                    for i,c in enumerate(practice102):
                        r=z.run("s",f"olmicro-practice-{i}",c["impulse"],c["payload"],c["oracle"],oracle_id=c["oracle_id"],
                            seed=c["seed"],recall=recall,learn=True,shots=int(i%2==0),empty_shots=int(i%2!=0),
                            cold_shots=HETEROGENEOUS_POLICY if hetero else True,shot_recall=True,peer_credit_policy="counterfactual-shot-v1",proposal_policy=POLICY)
                        if r["historical"]:raise ContractError("Olmicro replayed practice")
                        rows.append(r)
                        if (i+1)%48==0:print(f"{label}: {i+1}/192 practice",flush=True)
                    after=_source(z,"s")
                    if after["episode_count"]!=3236:raise ContractError("Olmicro practice count")
                    result={"practice":summarize(rows,practice102),"final":evaluate(z),"source_after":after}
                    if label=="olmicro":
                        selection=evaluate_selection(z,"s","o0",fresh102,dependencies_clear=False,proposal_policy=POLICY,recall=recall)
                        result["selection"]={k:selection[k] for k in ("id","reason","metrics","families","retention_policy")}
                    if _source(z,"s")!=after:raise ContractError("Olmicro assessment changed source")
                    report["branches"][label]=result
                finally:db.close()
            if _source(startpop,"s")!=startstate:raise ContractError("Olmicro original changed")
            report["paired"]={}
            for key in suites:
                report["paired"][key]={}
                for mode in ("recall","no_recall"):
                    a=report["branches"]["control"]["final"][key][mode]["cases"]
                    b=report["branches"]["olmicro"]["final"][key][mode]["cases"]
                    if [v["payload_sha256"] for v in a]!=[v["payload_sha256"] for v in b]:
                        raise ContractError("Olmicro paired task identity")
                    report["paired"][key][mode]={"gains":sum(not x["verified"] and y["verified"] for x,y in zip(a,b)),
                        "losses":sum(x["verified"] and not y["verified"] for x,y in zip(a,b))}
            if hetero:
                comparison={}
                for label in ("control","olmicro"):
                    old=reference["branches"][label];new=report["branches"][label]
                    delta={"practice":{"passed_delta":new["practice"]["passed"]-old["practice"]["passed"],
                        "o0":{k:new["practice"]["o0"][k]-old["practice"]["o0"][k] for k in old["practice"]["o0"]}},
                        "final":{}}
                    for key in suites:
                        delta["final"][key]={}
                        for mode in ("recall","no_recall"):
                            x=old["final"][key][mode]["cases"];y=new["final"][key][mode]["cases"]
                            if [v["payload_sha256"] for v in x]!=[v["payload_sha256"] for v in y]:
                                raise ContractError("heterogeneous paired case identity")
                            delta["final"][key][mode]={
                                "gains":sum(not a["verified"] and b["verified"] for a,b in zip(x,y)),
                                "losses":sum(a["verified"] and not b["verified"] for a,b in zip(x,y))}
                    comparison[label]=delta
                report["comparison_to_legacy"]=comparison
            _write(root/"report.json",report)
            members={f"original/{name}":(artifacts/name).read_bytes() for name in PIN}
            for name in ("manifest.json","adapter.safetensors"):
                members["u4/"+name]=(root/args.arm/"u4"/name).read_bytes()
                members["olmicro/"+name]=(root/"olmicro-expert"/name).read_bytes()
            for name in ("LICENSE","weights/networks/parity.json","weights/networks/parity.npz"):
                members["constructed/"+name]=(args.wsp_source/name).read_bytes()
            members.update({"origin.sqlite":origin98_bytes,"control.sqlite":(root/"result-control.sqlite").read_bytes(),
                "olmicro.sqlite":(root/"result-olmicro.sqlite").read_bytes(),"report.json":(root/"report.json").read_bytes(),
                "olmicro/source-pins.json":args.olmicro_pins.read_bytes(),"olmicro/source-receipt.json":(args.olmicro_data/"source-receipt.json").read_bytes()})
            metadata={"round":106 if hetero else 102,"arm":args.arm,"experimental_only":True,"model_id":MODEL_ID,"revision":REVISION,
                      "origin":startstate,"branches":{k:v["source_after"] for k,v in report["branches"].items()},
                      "constructed":kernel.provenance,"olmicro":olcore.m}
            if hetero:metadata.update(exposure_policy=HETEROGENEOUS_POLICY,reference=reference_pin)
            sealed_sha=write_checkpoint(root/"checkpoint.zip",members,metadata)
            manifest,loaded=read_checkpoint(root/"checkpoint.zip",expected_sha256=sealed_sha)
            if loaded!=members:raise ContractError("Olmicro checkpoint parity")
            _write(root/"checkpoint-receipt.json",{"sha256":sealed_sha,"manifest":manifest})
            # The frozen Olmicro prefix is exact external pinned material;
            # retain the adapter bytes and verify new runtime identity.
            restore=root/"restored-olmicro";restore.mkdir()
            for name in ("manifest.json","adapter.safetensors"):(restore/name).write_bytes(loaded["olmicro/"+name])
            restored_adapter=OlmicroPortCore(olkernel,transport,restore)
            wsp_restore=root/"restored-wsp"
            for name in ("LICENSE","weights/networks/parity.json","weights/networks/parity.npz"):
                dest=wsp_restore/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(loaded["constructed/"+name])
            restored_kernel=LoopedParityCore(wsp_restore)
            for label in ("control","olmicro"):
                path=root/f"restored-{label}.sqlite";path.write_bytes(loaded[label+".sqlite"])
                db=Cooperation(path)
                try:
                    q=pop(db,constructed=True,olmicro=label=="olmicro",restored_kernel=restored_kernel,adapter=restored_adapter)
                    if _source(q,"s")!=metadata["branches"][label]:raise ContractError("Olmicro restored source")
                    _,_,h=history(db)
                    if h[:len(start_history)]!=start_history or [x[0] for x in h[len(start_history):]]!=[f"olmicro-practice-{i}" for i in range(192)]:
                        raise ContractError("Olmicro restored history")
                    rows=[json.loads(raw) for (raw,) in db.db.execute(
                        "SELECT receipt FROM social_episodes_v1 WHERE session=? ORDER BY rowid",("s",))][len(start_history):]
                    if [_hash(r["payload"]) for r in rows]!=hashes102 or summarize(rows,practice102)!=report["branches"][label]["practice"]:
                        raise ContractError("Olmicro restored practice")
                    if label=="olmicro":
                        selection=report["branches"][label]["selection"]
                        raw=db.db.execute("SELECT report FROM social_selection_reports_v1 WHERE id=? AND session=?",
                            (selection["id"],"s")).fetchone()
                        if raw is None or _hash(json.loads(raw[0]))!=selection["id"]:raise ContractError("Olmicro restored selection")
                    # Replay one fixed frozen held case per suite, both modes,
                    # on the independently restored adapter and WSP kernel.
                    for key in suites:
                        c=suites[key][0]
                        for mode,flag in (("recall",True),("no_recall",False)):
                            copy=Cooperation()
                            try:
                                db.db.backup(copy.db);z=pop(copy,constructed=True,olmicro=label=="olmicro",
                                    restored_kernel=restored_kernel,adapter=restored_adapter)
                                r=z.run("s",f"{key}-held-0",c["impulse"],c["payload"],c["oracle"],
                                    oracle_id=c["oracle_id"],seed=c["seed"],learn=False,recall=flag,proposal_policy=POLICY)
                                saved=report["branches"][label]["final"][key][mode]["cases"][0]
                                if r["verified"]!=saved["verified"] or r["utility"]!=saved["utility"]:
                                    raise ContractError("Olmicro restored frozen parity")
                            finally:copy.close()
                finally:db.close()
            print(json.dumps({"status":"COMPLETED","arm":args.arm,"checkpoint_sha256":sealed_sha,"source":startstate,
                "practice_sha256":hashes102,"held_sha256":held102,"olmicro":olcore.m,
                "before":{k:{m:v["metrics"] for m,v in modes.items()} for k,modes in before.items()},
                "branches":{k:{"practice":v["practice"],"final":{s:{m:r["metrics"] for m,r in modes.items()} for s,modes in v["final"].items()},
                    "source_after":v["source_after"],"selection":v.get("selection")} for k,v in report["branches"].items()},
                "paired":report["paired"],"restart_verified":True,**({"exposure_policy":HETEROGENEOUS_POLICY,
                    "reference":reference_pin,"reused_diagnostic_holdout":True,
                    "comparison_to_legacy":report["comparison_to_legacy"]} if hetero else {})},indent=2))
        finally:source98.close()
    finally:origin.close();other.close()
    return 0
if __name__=="__main__":raise SystemExit(main())
