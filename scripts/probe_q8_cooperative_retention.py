"""Bounded two-family cooperative retention experiment; no runtime promotion.

Known relation readout (explicit reference port 0) + published WSP parity
(uniform token compatibility, ports 1/2). Local heads learn only verifier
feedback from matched exposure, then natural frozen participation. No forced
members, memoized predictions, oracle features or Q8 fitting during holdout.
"""
import argparse
import gc
import json
import random
from pathlib import Path
from time import perf_counter
import torch
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.qwen3_fragments import MODEL_ID,REVISION,extract,FragmentStore,DecoderSpan,_hash,_write
from vibeweights.fragment_adapters import FrozenPrefix,FragmentCompetence,fit_experiment,pool_latent
from vibeweights.blind_fragment import BlindNativePool
from vibeweights.q8_material import stage_q8_block
from vibeweights.q8_population import Q8NativePool
from vibeweights.factory import digest
from vibeweights.looped_wsp import LoopedParityCore
from vibeweights.looped_wsp_social import LoopedPortCore
from vibeweights.fragment_multiport import pack_ports,unpack_ports
from vibeweights.social_learning import SocialPopulation
from vibeweights.native_work_budget import exact_test_budget as work_budget
from vibeweights.native_buffer_budget import exact_test_budget as buffer_budget
from vibeweights.cooperative_retention import compare_coalitions
from probe_broader_competence import datasets,relation_cases
from probe_native_readout import fresh
from probe_readout_robustness import assess
from probe_three_domain_population import HELD_TEXTS
from probe_q8_functional_retention import PAIRS as PRIOR_PAIRS,TOKENIZER_SHA,PLAN,DEPTH

PAIRS=[
 ('The coral compass is above the linen basket.','The linen basket is below the coral compass.','The linen basket is above the coral compass.'),
 ('The mahogany lectern is left of the marble plinth.','The marble plinth is right of the mahogany lectern.','The marble plinth is left of the mahogany lectern.'),
 ('The jade thimble is below the silver chalice.','The silver chalice is above the jade thimble.','The silver chalice is below the jade thimble.'),
 ('The blue carafe is right of the orange saucer.','The orange saucer is left of the blue carafe.','The orange saucer is right of the blue carafe.'),
 ('The iron kettle is above the cotton hammock.','The cotton hammock is below the iron kettle.','The cotton hammock is above the iron kettle.'),
 ('The leather folio is left of the glass decanter.','The glass decanter is right of the leather folio.','The glass decanter is left of the leather folio.'),
 ('The tin whistle is below the oak metronome.','The oak metronome is above the tin whistle.','The oak metronome is below the tin whistle.'),
 ('The violet parasol is right of the yellow ottoman.','The yellow ottoman is left of the violet parasol.','The yellow ottoman is right of the violet parasol.')]
SEED=133001
MINIMUM=12
def require(ok,why):
    if not ok:raise ContractError(why)
def shifted(rows):
    return [(f"Given: {p} Claim: {q}",y) for p,a,b in rows for q,y in ((a,1),(b,0))]

class RelationReference:
    """Offline reference bridge, deliberately NOT a managed/admitted blind core."""
    id="relation";output_width=3
    def __init__(self,pool,head,head_sha):
        self.pool=pool;self.head={k:v.clone() for k,v in head.items()}
        self.head_sha=head_sha;self.tensor_sha=_hash({k:v.tolist() for k,v in self.head.items()})
        self.source={"store":pool.source_sha,"plan":PLAN,"pooling":"last-l2-v1","readout":head_sha,
                     "tensors":self.tensor_sha,"port":0}
        if isinstance(pool,Q8NativePool):self.source["q8"]=pool.material_source(PLAN)
        self.artifact_sha256=_hash({"contract":"cooperative-relation-reference-v1","source":self.source})
    def assert_live(self):
        require(_hash({"contract":"cooperative-relation-reference-v1","source":self.source})==self.artifact_sha256
            and self.source["store"]==_hash(self.pool.store.manifest)
            and self.tensor_sha==_hash({k:v.tolist() for k,v in self.head.items()}),"relation reference identity")
        if isinstance(self.pool,Q8NativePool):
            require(self.source["q8"]==self.pool.material_source(PLAN),"Q8 relation material identity")
    @torch.inference_mode()
    def contribute(self,payload):
        self.assert_live();tokens=unpack_ports(payload,3)[0]
        latent=pool_latent(self.pool._encode(PLAN,tokens),"last-l2-v1").cpu()
        score=float((self.head["w"]@latent+self.head["b"]).item())
        require(torch.isfinite(torch.tensor(score)).item(),"finite relation score")
        return (float(2*int(score>0)-1),0.,0.)
    def logical_workload(self,payload):
        return {"source":_hash(self.source),"segments":[len(unpack_ports(payload,3)[0])],
                "blocks":DEPTH,"readout_macs":self.head["w"].numel()}
    def named_buffer_requirements(self,payload):
        n=len(unpack_ports(payload,3)[0])
        bounds=(self.pool.workspace_boundaries(PLAN,[n]) if isinstance(self.pool,Q8NativePool)
                else [["Qwen explicit mask buffers",DecoderSpan.mask_payload_bytes(n)] for _ in PLAN])
        return {"device":str(self.pool.store.device),"boundaries":bounds}

def make_cases(rows,alphabet,seed,name):
    rng=random.Random(seed);result=[]
    for i,(tokens,label) in enumerate(rows):
        bits=[[rng.randrange(2) for _ in range(3+(i+j)%7)] for j in range(2)]
        payload=pack_ports([tokens,*[[alphabet[v] for v in b] for b in bits]])
        expected=[2*label-1,*[2*(sum(b)%2)-1 for b in bits]]
        result.append({"case":f"{name}-{i}","payload":payload,"payload_sha256":_hash(payload),
                       "expected":expected,"bits":bits})
    return result

def oracle_for(expected):
    def oracle(value):
        return value==tuple(expected),max(-1.,1.-sum(abs(x-y) for x,y in zip(value,expected))/3)
    return oracle

def head_snapshot(db):
    return db.db.execute("SELECT owner,peer,revision,episode,previous,weights,sha FROM social_heads_v1 ORDER BY owner,peer,revision").fetchall()

def run_arm(root,pool,head,head_sha,wsp,alphabet,train,held):
    relation=RelationReference(pool,head,head_sha)
    kernel=LoopedParityCore(wsp,device="cpu")
    parity=LoopedPortCore("parity",kernel,count=3,alphabet=alphabet,transport_sha256=TOKENIZER_SHA)
    cores=[relation,parity];owners=sorted(c.id for c in cores)
    db=Cooperation(root/"population.sqlite")
    def population():
        return SocialPopulation(db,cores,width=1,credit_policy="isolated-activation-v2",
            impulse_source_sha256=_hash(["constant-unlabeled-impulse",1.]),reference_abi="signed-binary-multiport-v1",
            experimental_policy="blind-fragment-v1")
    def execute(pop,case,*,learn=False,all_active=False,budgeted=True):
        payload=case["payload"];oracle=oracle_for(case["expected"])
        options=({"native_work_budget":work_budget(pop,payload,owners),
                  "native_buffer_budget":buffer_budget(pop,payload,owners)} if budgeted else {})
        r=pop.run("s",case["case"],[1.],payload,oracle,oracle_id="relation-and-parity-v1",
                  learn=learn,all_active=all_active,recall=True,**options)
        require(not r["shot_ids"],"unexpected forced inclusion")
        require(r["verified"]==(r["candidate"]==case["expected"]),"independent release oracle")
        if "parity" in r["members"]:
            require(r["contributions"]["parity"]==[0.,*case["expected"][1:]],"independent WSP output")
        return {**case,"receipt":r}
    try:
        pop=population()
        # Explicit structural admission separate from budgeted exposure.
        init=execute(pop,train[0],all_active=True,budgeted=False)
        # New episode ID: same input used for admission, not held-out evidence.
        practice=[{**c,"case":"learn-"+c["case"]} for c in train]
        training=[execute(pop,c,learn=True,all_active=True) for c in practice]
        frozen=head_snapshot(db)
        heads={f"{a}/{b}":{"weights":pop._head("s",a,b)[0].tolist(),"revision":pop._head("s",a,b)[1]}
               for a in owners for b in ["",*([x for x in owners if x!=a])]}
    finally:db.close()
    # Actual fresh journal handle and cold native reconstruction; no memo.
    pool.trim([]);kernel.release_weights()
    require(pool.weight_bytes()==0 and kernel.parameter_bytes()==0,"cold owned weight reset")
    db=Cooperation(root/"population.sqlite")
    try:
        pop=population();results={}
        require(head_snapshot(db)==frozen,"head restart equality")
        for name,cases in held.items():
            results[name]=[execute(pop,c) for c in cases]
        require(head_snapshot(db)==frozen,"held evaluation changed learned heads")
        size=pool.weight_bytes()+kernel.parameter_bytes()+sum(t.numel()*t.element_size() for t in relation.head.values())
        return {"identity":pop.identities,"heads":heads,"training_verified":sum(c["receipt"]["verified"] for c in training),
                "training":training,"initial":init,"held":results,"frozen_heads_verified":True,
                "cold_reload":True,"owned_weight_bytes":size,"qwen_weight_bytes":pool.weight_bytes()}
    finally:db.close();pool.trim([]);kernel.release_weights()

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--output",type=Path,required=True)
    p.add_argument("--wsp-source",type=Path,required=True);a=p.parse_args()
    root=a.output.resolve();root.mkdir(parents=True,exist_ok=False);start=perf_counter();torch.set_num_threads(2)
    from huggingface_hub import snapshot_download
    from tokenizers import Tokenizer
    src=Path(snapshot_download(MODEL_ID,revision=REVISION,allow_patterns=["config.json","model.safetensors","LICENSE","tokenizer.json"]))
    require(digest(src/"tokenizer.json")==TOKENIZER_SHA,"tokenizer pin")
    tok=Tokenizer.from_file(str(src/"tokenizer.json"))
    def code(rows):return [(tuple(tok.encode(t,add_special_tokens=False).ids),y) for t,y in rows]
    alphabet=tuple(tok.encode(v,add_special_tokens=False).ids[0] for v in ("0","1"))
    require(all(tok.encode(v,add_special_tokens=False).ids==[x] for v,x in zip(("0","1"),alphabet)) and len(set(alphabet))==2,"parity alphabet")
    old=datasets()["relation"];clean,shift=fresh();train,admission=map(code,old[:2])
    held_text={"clean":relation_cases(PAIRS),"shift":shifted(PAIRS)}
    held_coded={k:code(v) for k,v in held_text.items()}
    known=[*old,clean["relation"],shift["relation"],HELD_TEXTS[2],relation_cases(PRIOR_PAIRS),shifted(PRIOR_PAIRS)]
    seen={t for rows in known for t,_ in code(rows)}
    for rows in held_coded.values():
        tokens={t for t,_ in rows}
        require(len(rows)==len(tokens)==16 and sum(y for _,y in rows)==8 and not (seen&tokens),"fixture split")
        seen.update(tokens)
    require(all(1<=len(t)<=63 and not set(t)<=set(alphabet) for rows in (train,admission,*held_coded.values()) for t,_ in rows),"transport disjointness")
    practice=make_cases(train,alphabet,SEED,"practice")
    held={k:make_cases(rows,alphabet,SEED+i+1,k) for i,(k,rows) in enumerate(held_coded.items())}
    hashes=[c["payload_sha256"] for rows in (practice,*held.values()) for c in rows]
    require(len(hashes)==len(set(hashes)),"distinct coalition inputs")
    extract(src,root/"fragments",model_id=MODEL_ID,revision=REVISION,origin="PRETRAINED",scales=[6,8,16])
    store=FragmentStore(root/"fragments",device="cpu",max_tokens=128)
    enc=FrozenPrefix(store,DEPTH,pooling="last-l2-v1")
    spec=fit_experiment(enc,train,admission,topic="relation",training_oracle="broader-train-v1",holdout_oracle="broader-admission-v1",
        output=root/"head",conditioning="train-centered-radius-v1")
    report={"status":"BASELINE_NOT_REPRODUCED","scope":"two-family fixed port reference; trained local participation, no autonomous semantic discovery or production admission",
            "source":store.manifest["source"],"fixtures":held_text,"fixture_sha256":_hash(held_text),"fit":spec,"results":{}}
    def finish():
        report["elapsed_seconds"]=perf_counter()-start;_write(root/"report.json",report)
        print(json.dumps({k:v for k,v in report.items() if k not in ("fit","historical_gate","source","arms","fixtures")},indent=2))
    if not spec["report"]["admitted"]:finish();return 0
    e=FragmentCompetence(enc,root/"head")
    report["historical_gate"]={k:assess(enc,root/"head",code(rows),spec) for k,rows in (("clean",clean["relation"]),("shift",shift["relation"]))}
    if not all(v["passed"]==16 and v["reload_verified"] for v in report["historical_gate"].values()):finish();return 0
    head={k:e.t[k].clone() for k in ("w","b")};head_sha=spec["adapter_sha256"]
    del e,enc;gc.collect()
    fp=BlindNativePool(store,separator=1);(root/"fp32").mkdir()
    f=run_arm(root/"fp32",fp,head,head_sha,a.wsp_source,alphabet,practice,held)
    del fp;gc.collect()
    pins={i:(root/"q8-material"/str(i),stage_q8_block(store,i,root/"q8-material"/str(i))) for i in range(DEPTH)}
    (root/"original-blocks").mkdir()
    for i in range(DEPTH):
        path=store.root/(store.manifest["blocks"][i]["sha256"]+".safetensors")
        path.rename(root/"original-blocks"/path.name)
    q=Q8NativePool(store,separator=1,materials=pins);(root/"q8").mkdir()
    z=run_arm(root/"q8",q,head,head_sha,a.wsp_source,alphabet,practice,held)
    require(z["owned_weight_bytes"]<f["owned_weight_bytes"],"Q8 owned payload reduction")
    require(digest(root/"head"/"adapter.safetensors")==head_sha,"readout unchanged")
    report["results"]={k:compare_coalitions(f["held"][k],z["held"][k],minimum_joint=MINIMUM) for k in held}
    same_heads=f["heads"]==z["heads"]
    report.update(status="COMPLETED",arms={"fp32":f,"q8":z},matched_final_heads=same_heads,
        training_verified={"fp32":f["training_verified"],"q8":z["training_verified"]},
        fp32_owned_weight_bytes=f["owned_weight_bytes"],q8_owned_weight_bytes=z["owned_weight_bytes"],
        original_free_q8_reload=True,readout_sha256=head_sha,
        bounded_cooperative_retention=same_heads and all(v["status"]=="BOUNDED_COOPERATIVE_RETENTION_PASS" for v in report["results"].values()))
    finish();return 0

if __name__=="__main__":raise SystemExit(main())
