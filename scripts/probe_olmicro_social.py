"""Real pinned Olmicro and Qwen tokenizer, technical ABI smoke only."""
import argparse
import json
from pathlib import Path
import torch
from huggingface_hub import snapshot_download
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.factory import digest
from vibeweights.qwen3_fragments import MODEL_ID,REVISION,_hash
from vibeweights.olmicro_native import NativeOlmicroPrefix
from vibeweights.olmicro_social import ExactTokenTransport,OlmicroPortCore,stage_olmicro,MATERIAL_SHA
from vibeweights.fragment_multiport import pack_ports
from vibeweights.social_learning import SocialPopulation,AffineSocialCore
from vibeweights.social_selection import _source
from vibeweights.logical_workload import measure

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--data",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True);p.add_argument("--device",default="cpu");a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=False)
    receipt=json.loads((a.data/"source-receipt.json").read_text());root=a.data/"model"
    kernel=NativeOlmicroPrefix.from_source(root,receipt,a.output/"prefix.safetensors",device=a.device)
    assert kernel.sha256==MATERIAL_SHA
    source=Path(snapshot_download(MODEL_ID,revision=REVISION,allow_patterns=["tokenizer.json"],local_dir=a.output/"qwen-tokenizer"))/"tokenizer.json"
    transport=ExactTokenTransport(source,root/"tokenizer.json",source_sha256=digest(source))
    from tokenizers import Tokenizer
    tok=Tokenizer.from_file(str(source))
    words=("The weather was wonderfully pleasant.","Who opened the door?","München is in Germany.")
    parts=[tuple(tok.encode(t,add_special_tokens=False).ids) for t in words]
    assert all(transport.represent(p) is not None for p in parts)
    assert transport.represent((999999,)) is None
    payload=pack_ports(parts)
    manifest=stage_olmicro(kernel,transport,a.output/"expert",id="o0",count=3,seed=101001)
    core=OlmicroPortCore(kernel,transport,a.output/"expert")
    features,valid=core.features(payload)
    assert valid and features.device==kernel.device
    assert all(v.device==kernel.device for v in core._t.values())
    value=core.contribute(payload)
    assert value==core.contribute(payload)
    assert core.contribute(pack_ports([[999999]]*3))==(0.,0.,0.)
    before=kernel.resident_weight_bytes()+core.adapter_bytes()
    core.release_adapter();kernel.release_weights()
    core.release_adapter();kernel.release_weights()
    assert kernel.resident_weight_bytes()==0 and core.adapter_bytes()==0
    assert digest(kernel.material)==MATERIAL_SHA
    assert core.contribute(payload)==value
    assert kernel.resident_weight_bytes()+core.adapter_bytes()==before
    rebuilt=OlmicroPortCore(kernel,transport,a.output/"expert")
    assert rebuilt.artifact_sha256==core.artifact_sha256 and rebuilt.contribute(payload)==value
    db=Cooperation()
    try:
        zero=AffineSocialCore("base",[[0.]*len(payload)]*3,[0.]*3)
        opts=dict(width=1,credit_policy="isolated-activation-v2",impulse_source_sha256="2"*64,
                  reference_abi="signed-binary-multiport-v1")
        try:SocialPopulation(db,[core],**opts)
        except ContractError:pass
        else:raise ContractError("Olmicro admitted outside experiment")
        pop=SocialPopulation(db,[zero],experimental_policy="blind-fragment-v1",**opts)
        # Oracle here only checks smoke mechanics, not semantic competence.
        oracle=lambda v:(v==(0.,0.,0.),1. if v==(0.,0.,0.) else -1.)
        pop.run("s","genesis",[1.],payload,oracle,oracle_id="test",all_active=True)
        old=_source(pop,"s");pop=pop.extend("s",[core],expected_sha=_hash(pop.spec))
        state=_source(pop,"s")
        assert state["heads_sha256"]==old["heads_sha256"]
        assert db.db.execute("SELECT COUNT(*) FROM social_heads_v1 WHERE owner='o0' OR peer='o0'").fetchone()[0]==0
        row=pop.run("s","smoke",[1.],payload,oracle,oracle_id="test",all_active=True,learn=False)
        assert tuple(row["contributions"]["o0"])==value
        work=measure(pop,row)
        lengths=[len(transport.represent(x)) for x in parts]
        counts=work["native"][MATERIAL_SHA]
        assert counts["recurrent_token_visits"]==4*sum(lengths)
        assert counts["causal_pair_block_visits"]==sum(n*(n+1)//2 for n in lengths)
        assert _source(pop,"s")["heads_sha256"]==state["heads_sha256"]
    finally:db.close()
    report={"status":"COMPLETED","source":manifest["source"],"manifest_sha256":core.artifact_sha256,
            "source_tokens":[len(x) for x in parts],"target_tokens":lengths,"value":list(value),
            "workload":work,"reloaded":True,"neutral_admission":True,
            "resident_bytes_before_release":before,"resident_bytes_after_release":0,
            "resident_bytes_after_reload":kernel.resident_weight_bytes()+core.adapter_bytes(),
            "device":str(kernel.device),"hip":torch.version.hip,"cuda":torch.version.cuda,
            "scope":"technical transport and experimental admission, not learned competence"}
    (a.output/"report.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report,indent=2))
    return 0
if __name__=="__main__":raise SystemExit(main())
