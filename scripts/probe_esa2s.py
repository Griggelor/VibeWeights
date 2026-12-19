"""Native sequence comparison on fresh authorized synthetic evidence."""
import argparse,hashlib,json
from pathlib import Path
from vibeweights.dialogue_learning import require
from probe_native_bootstrap_comparison import load_candidate,model_hash
from probe_native_private_observation_reception import PARENT,setup
from probe_scoped_causal_learning import generate, prompt, tensor_hash
from esa2s_scope import CONTRACT,WORLDS,LIMIT,experiment

def run(world,expected=None):
    m,t,info=load_candidate("phi",offline=True,expected=expected)
    require(model_hash(m)==PARENT==info["state_sha256"],"exact frozen Phi parent")
    import torch

    def score(p, label, prefix_hash):
        ids = prompt(t, p)["input_ids"]
        require(tensor_hash(ids) == prefix_hash, "same prompt as free answer")
        tokens = t.encode(label, add_special_tokens=False) + [info["eos"][0]]
        require(1 < len(tokens) <= LIMIT, "bounded sequence")
        targets = torch.tensor(tokens, dtype=torch.long)
        x = torch.cat((ids, targets[:-1].unsqueeze(0)), dim=1)
        with torch.inference_mode():
            output = m(input_ids=x, attention_mask=torch.ones_like(x), use_cache=False)
            logits = output.logits[0, ids.shape[1]-1:].double()
            require(logits.shape[0] == len(tokens), "aligned next-token logits")
            terms = logits.log_softmax(-1).gather(1, targets[:, None]).flatten()
        return dict(tokens=tokens, token_logp=terms.tolist(), logp=terms.sum().item())

    result=experiment(world,lambda p:generate(m,t,info,p,limit=LIMIT),score)
    require(model_hash(m)==PARENT,"unchanged native parent")
    return dict(contract=CONTRACT,world=world,source=info,training_steps=0,
                admission=False,**result)

def dump(p,v):p.write_bytes((json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--phase",choices=("download-model","run","cold"),required=True)
    p.add_argument("--world",choices=WORLDS);p.add_argument("--output",type=Path);a=p.parse_args()
    setup()
    if a.phase=="download-model":load_candidate("phi")
    elif a.phase=="run":
        a.output.mkdir(parents=True,exist_ok=False);dump(a.output/"report.json",run(a.world))
    else:
        f=a.output/"report.json";old=json.loads(f.read_bytes());new=run(a.world,old["source"])
        require(new==old,"independent actual native cold")
        dump(a.output/"cold.json",dict(status="COLD_EXACT",report_sha256=hashlib.sha256(f.read_bytes()).hexdigest(),
            native_calls=new["native_calls"],native_outputs_regenerated=True,admission=False))

