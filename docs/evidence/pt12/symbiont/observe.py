"""PT12A. Read only question fields. Greedy Qwen3 text and two pre-answer residuals."""
from hashlib import sha256
import json
from pathlib import Path
import sys
import time

SOURCES = {
    'base': ('Qwen/Qwen3-0.6B-Base','da87bfb608c14b7cf20ba1ce41287e8de496c0cd',
             'cd2a512003e2f9f3cd3c32a9c3573f820bb28c940f73c57b1ddaa983d9223eba'),
    'instruct': ('Qwen/Qwen3-0.6B','c1899de289a04d12100db370d81485cdf75e47ca',
                 'f47f71177f32bcd101b7573ec9171e6a57f4f4d31148d38e382306f42996874b'),
}
PREFIX = {
    'capital': 'Country -> Capital city\nFrance -> Paris\nGermany -> Berlin\nJapan -> Tokyo\n',
    'symbol': 'Chemical element -> Symbol\nhydrogen -> H\noxygen -> O\niron -> Fe\n',
    'german': 'English -> German\ndog -> Hund\nwater -> Wasser\nbook -> Buch\n',
}


def prompts(path):
    keys = [tuple(x.split('\t')[:2]) for x in path.read_text('utf8').splitlines()]
    if len(set(keys)) != 180 or len(keys)!=180:
        raise ValueError('incomplete inputs')
    return [(d,q,PREFIX[d]+q+' ->') for d,q in keys]


def observe(name, path, make_prompts=None):
    import torch
    import transformers
    from huggingface_hub import snapshot_download
    from transformers import AutoTokenizer, Qwen3ForCausalLM
    repo,rev,digest = SOURCES['base' if name=='short' else name]
    from hashlib import file_digest
    parts = digest if isinstance(digest,dict) else {'model.safetensors':digest}
    if not parts or any(Path(p).name!=p or not p.endswith('.safetensors') for p in parts):
        raise ValueError('invalid model inventory')
    directory = Path(snapshot_download(repo,revision=rev,allow_patterns=[
        'config.json',*parts,'model.safetensors.index.json','tokenizer.json','tokenizer_config.json','LICENSE']))
    if 'model.safetensors' not in parts:
        index = json.loads((directory/'model.safetensors.index.json').read_bytes())
        if set(index['weight_map'].values())!=set(parts) or (directory/'model.safetensors').exists():
            raise ValueError('unexpected shards')
    for part,expected in parts.items():
        with (directory/part).open('rb') as f:
            if file_digest(f,'sha256').hexdigest()!=expected:
                raise ValueError('unexpected weights')
    tokenizer = AutoTokenizer.from_pretrained(directory,local_files_only=True,trust_remote_code=False)
    tokenizer.padding_side='left'
    if tokenizer.pad_token_id is None:
        tokenizer.pad_token=tokenizer.eos_token
    model = Qwen3ForCausalLM.from_pretrained(directory,local_files_only=True,
                use_safetensors=True,dtype=torch.float32,attn_implementation='sdpa')
    if len(model.model.layers)!=28:
        raise ValueError('unexpected depth')
    if name=='short':
        model.model.layers = model.model.layers[:14]
        model.config.num_hidden_layers=14
        model.config.layer_types=model.config.layer_types[:14]
    model.eval().requires_grad_(False)
    depth = len(model.model.layers)
    print(repo,rev,depth,torch.__version__,transformers.__version__,flush=True)
    records = []
    items = prompts(path) if make_prompts is None else make_prompts(tokenizer,path)
    # Fixed random projection. Same matrix for both sites and every checkpoint.
    rng = torch.Generator().manual_seed(12001)
    proj = torch.randn(model.config.hidden_size,96,generator=rng)
    start = time.monotonic()
    with torch.inference_mode():
        for offset in range(0,len(items),12):
            batch = items[offset:offset+12]
            inputs = tokenizer([p for _,_,p in batch],return_tensors='pt',
                               padding=True,add_special_tokens=False)
            ids, mask = inputs.input_ids,inputs.attention_mask
            past = None
            traces = {}
            def capture(layer):
                def hook(module, args, result):
                    x = result if torch.is_tensor(result) else result[0]
                    if layer not in traces:
                        traces[layer] = torch.nn.functional.normalize(x[:,-1],dim=-1) @ proj
                return hook
            sites = (14,24) if depth==28 else (7,14)
            handles = [model.model.layers[i-1].register_forward_hook(capture(i)) for i in sites]
            answers = [[] for _ in batch]
            gaps = [[] for _ in batch]
            done = set()
            try:
                for step in range(8):
                    positions = (mask.cumsum(-1)-1).clamp(min=0)[:,-ids.shape[1]:]
                    out = model(input_ids=ids,attention_mask=mask,position_ids=positions,
                                past_key_values=past,use_cache=True,logits_to_keep=1)
                    logits = out.logits[:,-1]
                    if not torch.isfinite(logits).all():
                        raise ValueError('bad logits')
                    top = logits.topk(2)
                    ids = top.indices[:,:1]
                    past = out.past_key_values
                    mask = torch.cat([mask,torch.ones_like(ids)],dim=1)
                    for i,tok in enumerate(ids[:,0].tolist()):
                        if i in done:
                            continue
                        text = tokenizer.decode(answers[i]+[tok],skip_special_tokens=True)
                        if tok==tokenizer.eos_token_id or '\n' in text:
                            done.add(i)
                        if tok!=tokenizer.eos_token_id:
                            answers[i].append(tok)
                        gaps[i].append(round(float(top.values[i,0]-top.values[i,1]),5))
                    if len(done)==len(batch):
                        break
            finally:
                for handle in handles:
                    handle.remove()
            for i,(domain,q,p) in enumerate(batch):
                answer = tokenizer.decode(answers[i],skip_special_tokens=True).split('\n')[0].strip()
                latent = torch.cat([traces[k][i] for k in sites])
                if not torch.isfinite(latent).all():
                    raise ValueError('bad activations')
                records.append(dict(domain=domain,subject=q,answer=answer,gaps=gaps[i],
                       stopped=i in done,features=(latent*32).round().clamp(-127,127).int().tolist()))
            print(len(records),'questions',round(time.monotonic()-start,1),'sec',flush=True)
    return dict(name=name,repo=repo,revision=rev,sha256=digest,depth=depth,sites=sites,
                torch=torch.__version__,transformers=transformers.__version__,rows=records)


if __name__=='__main__':
    target = sys.argv[1]
    result = observe(target,Path(__file__).with_name('facts.tsv'))
    Path(target+'.json').write_text(json.dumps(result,ensure_ascii=False,allow_nan=False,
                                      sort_keys=True,separators=(',',':'))+'\n','utf8')
