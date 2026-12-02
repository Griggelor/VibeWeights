"""Fixed dev65 relation readout, same weights under FP32 and Q8, fresh paired cases.

No Q8 fit, no threshold search, no promotion, no new model family. Existing
binary family is revisited only to measure precision retention of a previously
demonstrated positive baseline; no optimization of its task score.
"""
import argparse
import gc
import json
from pathlib import Path
from time import perf_counter
import torch
from vibeweights.abi import ContractError
from vibeweights.qwen3_fragments import MODEL_ID,REVISION,extract,FragmentStore,_hash,_write
from vibeweights.fragment_adapters import FrozenPrefix,FragmentCompetence,fit_experiment,pool_latent
from vibeweights.q8_material import stage_q8_block
from vibeweights.q8_population import Q8NativePool
from vibeweights.retention_gate import paired_retention
from vibeweights.factory import digest
from probe_broader_competence import datasets,relation_cases
from probe_native_readout import fresh
from probe_readout_robustness import assess
from probe_three_domain_population import HELD_TEXTS

DEPTH=16
PLAN=[[0,8],[8,16]]
MINIMUM=12
PAIRS=[
    ('The saffron satchel is above the indigo abacus.','The indigo abacus is below the saffron satchel.','The indigo abacus is above the saffron satchel.'),
    ('The birch easel is left of the wicker hamper.','The wicker hamper is right of the birch easel.','The wicker hamper is left of the birch easel.'),
    ('The obsidian mortar is below the bronze astrolabe.','The bronze astrolabe is above the obsidian mortar.','The bronze astrolabe is below the obsidian mortar.'),
    ('The velvet beret is right of the canvas rucksack.','The canvas rucksack is left of the velvet beret.','The canvas rucksack is right of the velvet beret.'),
    ('The alabaster goblet is above the enamel basin.','The enamel basin is below the alabaster goblet.','The enamel basin is above the alabaster goblet.'),
    ('The garnet brooch is left of the opal locket.','The opal locket is right of the garnet brooch.','The opal locket is left of the garnet brooch.'),
    ('The spruce sled is below the willow trellis.','The willow trellis is above the spruce sled.','The willow trellis is below the spruce sled.'),
    ('The cobalt thermos is right of the ochre canister.','The ochre canister is left of the cobalt thermos.','The ochre canister is right of the cobalt thermos.')]
TOKENIZER_SHA="c0382117ea329cdf097041132f6d735924b697924d6f6fc3945713e96ce87539"

def require(ok,why):
    if not ok:raise ContractError(why)

@torch.inference_mode()
def fp_scores(encoder,head,cases):
    return [float((head["w"]@encoder.features(t)+head["b"]).item()) for t,_ in cases]

@torch.inference_mode()
def q_scores(pool,head,cases):
    return [float((head["w"]@pool_latent(pool._encode(PLAN,t),'last-l2-v1').cpu()+head["b"]).item()) for t,_ in cases]

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True)
    a=parser.parse_args();root=a.output.resolve();root.mkdir(parents=True,exist_ok=False)
    torch.set_num_threads(2);start=perf_counter()
    from huggingface_hub import snapshot_download
    from tokenizers import Tokenizer
    src=Path(snapshot_download(MODEL_ID,revision=REVISION,allow_patterns=["config.json","model.safetensors","LICENSE","tokenizer.json"]))
    require(digest(src/"tokenizer.json")==TOKENIZER_SHA,"tokenizer pin")
    tok=Tokenizer.from_file(str(src/"tokenizer.json"))
    def code(rows):return [(tuple(tok.encode(t,add_special_tokens=False).ids),y) for t,y in rows]
    old=datasets()["relation"];clean,shift=fresh()
    fresh_cases={"clean":relation_cases(PAIRS),
        "shift":[(f"Given: {p} Claim: {q}",y) for p,a,b in PAIRS for q,y in ((a,1),(b,0))]}
    known=[*old,clean["relation"],shift["relation"],HELD_TEXTS[2]]
    train,admission=map(code,old[:2])
    held={k:code(v) for k,v in fresh_cases.items()}
    seen={t for rows in known for t,_ in code(rows)}
    for rows in held.values():
        tokens={t for t,_ in rows}
        require(len(rows)==16 and len(tokens)==16 and sum(y for _,y in rows)==8 and not (seen&tokens),"fresh fixture split")
        require(all(1<=len(t)<=63 for t,_ in rows),"fixture token bound")
        seen.update(tokens)
    extract(src,root/"fragments",model_id=MODEL_ID,revision=REVISION,origin="PRETRAINED",scales=[6,8,16])
    store=FragmentStore(root/"fragments",device="cpu",max_tokens=128)
    enc=FrozenPrefix(store,DEPTH,pooling="last-l2-v1")
    spec=fit_experiment(enc,train,admission,topic="relation",training_oracle="broader-train-v1",
                        holdout_oracle="broader-admission-v1",output=root/"head",conditioning="train-centered-radius-v1")
    report={"status":"BASELINE_NOT_REPRODUCED","scope":"single existing binary relation reference, paired clean/shift correlate; no population admission",
            "source":store.manifest["source"],"fixtures":fresh_cases,"depth":DEPTH,"plan":PLAN,
            "minimum_fp32_correct_per_split":MINIMUM,"fit":spec,"results":{}}
    if not spec["report"]["admitted"]:
        _write(root/"report.json",report);print(json.dumps(report,indent=2));return 0
    expert=FragmentCompetence(enc,root/"head")
    report["historical_gate"]={k:assess(enc,root/"head",code(rows),spec)
                               for k,rows in (("clean",clean["relation"]),("shift",shift["relation"]))}
    if not all(row["passed"]==16 and row["reload_verified"] for row in report["historical_gate"].values()):
        _write(root/"report.json",report);print(json.dumps(report,indent=2));return 0
    head={k:v.clone() for k,v in expert.t.items()}
    f={k:fp_scores(enc,head,rows) for k,rows in held.items()}
    fp_bytes=enc.core_bytes+enc.embedding_bytes
    del enc,expert;gc.collect()
    pins={i:(root/"q8"/str(i),stage_q8_block(store,i,root/"q8"/str(i))) for i in range(DEPTH)}
    # Preserve extracted files but make the FP32 blocks inaccessible to Q8.
    (root/"original-blocks").mkdir()
    for i in range(DEPTH):
        path=store.root/(store.manifest["blocks"][i]["sha256"]+".safetensors")
        path.rename(root/"original-blocks"/path.name)
    pool=Q8NativePool(store,separator=1,materials=pins)
    q={k:q_scores(pool,head,rows) for k,rows in held.items()}
    q_bytes=pool.weight_bytes()
    require(q_bytes<fp_bytes,"persistent payload reduction")
    pool.trim([])
    require(pool.weight_bytes()==0,"Q8 release")
    for k,rows in held.items():
        require(q_scores(pool,head,rows)==q[k],"original-free exact score reload")
        report["results"][k]=paired_retention([y for _,y in rows],f[k],q[k],minimum_correct=MINIMUM)
    require(digest(root/"head"/"adapter.safetensors")==spec["adapter_sha256"],"unchanged readout weights")
    report.update(status="COMPLETED",fp32_weight_bytes=fp_bytes,q8_weight_bytes=q_bytes,
        original_free_exact_reload=True,q8_material=pool.material_source(PLAN),
        bounded_retention=all(row["status"]=="BOUNDED_RETENTION_PASS" for row in report["results"].values()),
        fixture_sha256=_hash(fresh_cases),elapsed_seconds=perf_counter()-start)
    _write(root/"report.json",report)
    print(json.dumps({k:v for k,v in report.items() if k not in ("fit","historical_gate","source")},indent=2))
    return 0
if __name__=="__main__":raise SystemExit(main())
