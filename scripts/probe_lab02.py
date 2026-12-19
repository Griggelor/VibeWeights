"""Learning Lab 02 on fresh authorized synthetic evidence."""
import argparse,hashlib,json
from pathlib import Path
from vibeweights.dialogue_learning import require
from probe_native_bootstrap_comparison import load_candidate,model_hash
from probe_native_private_observation_reception import PARENT,setup
from probe_scoped_causal_learning import generate, prompt, tensor_hash
from lab02_numbers import LABELS, CONTRACT,WORLDS,LIMIT,experiment

def run(world,expected=None):
    m,t,info=load_candidate("phi",offline=True,expected=expected)
    require(model_hash(m)==PARENT==info["state_sha256"],"exact frozen Phi parent")
    import torch

    encoded = [t.encode(label, add_special_tokens=False) for label in LABELS]
    require(all(len(ids) == 1 for ids in encoded), "single-token labels")
    ids = torch.tensor([v[0] for v in encoded], dtype=torch.long)
    require(len(set(ids.tolist())) == len(LABELS), "distinct labels")
    eos = info["eos"][0]

    @torch.inference_mode()
    def ask(text):
        captured = []
        def capture(module, args, output):
            if not captured:
                captured.append(output[0, -1].detach().double().clone())
        handle = m.get_output_embeddings().register_forward_hook(capture)
        try:
            answer = generate(m, t, info, text, limit=LIMIT)
        finally:
            handle.remove()
        x = prompt(t, text)["input_ids"]
        require(tensor_hash(x) == answer["prefix_sha256"], "same prefix")
        first = captured[0].log_softmax(-1)
        require(bool(torch.isfinite(first).all()), "finite logits")
        # Score only the continuation EOS in one batch, with identical cached prefixes.
        out = m(input_ids=x, attention_mask=torch.ones_like(x), use_cache=True)
        cache = out.past_key_values
        delta = (out.logits[0, -1, ids].double() - captured[0][ids]).abs().max().item()
        del out
        cache.batch_repeat_interleave(len(LABELS))
        mask = torch.ones((len(LABELS), x.shape[1]+1), dtype=torch.long)
        nxt = m(input_ids=ids[:, None], attention_mask=mask, past_key_values=cache, use_cache=True)
        stop = nxt.logits[:, -1].double().log_softmax(-1)[:, eos]
        require(bool(torch.isfinite(stop).all()), "finite stop")
        values = {}
        for i, label in enumerate(LABELS):
            p = first[ids[i]].item()
            values[label] = dict(token=int(ids[i]), first=p, eos=stop[i].item(),
                                 total=p+stop[i].item(), rank=1+int((first > p).sum()))
        top = first.topk(5)
        return answer, dict(values=values, eos_id=eos, prefill_delta=delta,
                            top_ids=top.indices.tolist(), top_logp=top.values.tolist(),
                            greedy_matches=int(first.argmax()) == answer["tokens"][0])

    result = experiment(world, ask)
    require(model_hash(m) == PARENT, "unchanged native parent")
    return dict(contract=CONTRACT, world=world, source=info, **result)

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


