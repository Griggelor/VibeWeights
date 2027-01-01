"""Record only pairwise logits and a small projection, never model files."""
from hashlib import sha256, file_digest
import inspect
import json
import math
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from time import perf_counter

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from questions import questions, signature

SOURCES = {'qwen':'Qwen/Qwen3-0.6B','phi':'microsoft/phi-1_5',
           'granite':'ibm-granite/granite-4.0-350m'}


def fetch(url, path):
    subprocess.run(['curl','-fsSL','--retry','3','--max-time','400','-o',str(path),url],
                   check=True,timeout=900)


def prepare(name, directory):
    repo = SOURCES[name]
    recorded = HERE/(name+'.json')
    revision = json.loads(recorded.read_bytes())['meta']['revision'] if recorded.exists() else None
    if name=='qwen':
        revision = 'c1899de289a04d12100db370d81485cdf75e47ca'
    url = 'https://huggingface.co/api/models/'+repo
    if revision:
        url += '/revision/'+revision
    fetch(url+'?blobs=true',directory/'info.json')
    info = json.loads((directory/'info.json').read_bytes())
    rev = info['sha']
    if (not re.fullmatch('[a-f0-9]{40}',rev) or (revision and rev!=revision)
            or info['id']!=repo):
        raise ValueError('inconsistent revision')
    files = {f['rfilename']:f for f in info['siblings']}
    digest = files['model.safetensors']['lfs']['sha256']
    if recorded.exists() and digest!=json.loads(recorded.read_bytes())['meta']['sha256']:
        raise ValueError('unexpected artifact')
    print(repo,rev,digest,flush=True)
    for f in ('config.json','tokenizer_config.json','tokenizer.json','model.safetensors'):
        fetch(f'https://huggingface.co/{repo}/resolve/{rev}/{f}',directory/f)
    with (directory/'model.safetensors').open('rb') as src:
        if file_digest(src,'sha256').hexdigest()!=digest:
            raise ValueError('weight checksum')
    return dict(model=repo,revision=rev,sha256=digest)


def collect(name,prompts):
    import torch
    import transformers
    from transformers import AutoModelForCausalLM, AutoTokenizer
    torch.set_num_threads(3)
    with tempfile.TemporaryDirectory() as work, torch.inference_mode():
        root = Path(work)
        meta = prepare(name,root)
        tokenizer = AutoTokenizer.from_pretrained(root,local_files_only=True,trust_remote_code=False)
        model = AutoModelForCausalLM.from_pretrained(root,local_files_only=True,
              trust_remote_code=False,dtype=torch.float32,use_safetensors=True).eval()
        variants = [tokenizer.encode(s,add_special_tokens=False) for s in (' A',' B')]
        if any(len(v)!=1 for v in variants) or variants[0]==variants[1]:
            raise ValueError(f'not two single tokens {variants}')
        choices = [v[0] for v in variants]
        outputs = []
        projections = []
        total = 0
        start = perf_counter()
        extra = {'logits_to_keep':1} if 'logits_to_keep' in inspect.signature(model.forward).parameters else {}
        for offset in range(0,len(prompts),4):
            seq = [tokenizer.encode(t,add_special_tokens=False) for t in prompts[offset:offset+4]]
            for prompt,ids in zip(prompts[offset:offset+4],seq,strict=True):
                if any(tokenizer.encode(prompt+s,add_special_tokens=False)!=ids+[token]
                       for s,token in zip((' A',' B'),choices,strict=True)):
                    raise ValueError('prompt token boundary')
            total += sum(map(len,seq))
            # Left padding keeps all answer positions at the final token.
            length = max(map(len,seq))
            tokens = torch.tensor([[0]*(length-len(x))+x for x in seq])
            mask = torch.tensor([[0]*(length-len(x))+[1]*len(x) for x in seq])
            pos = (mask.cumsum(-1)-1).clamp(min=0)
            out = model(input_ids=tokens,attention_mask=mask,position_ids=pos,
                        output_hidden_states=True,use_cache=False,**extra)
            delta = out.logits[:,-1,choices[1]]-out.logits[:,-1,choices[0]]
            outputs.extend(delta.tolist())
            states = out.hidden_states
            vectors = torch.cat([states[i][:,-1] for i in (len(states)//2,-1)],dim=1)
            if offset==0:
                random = torch.Generator().manual_seed(120501)
                matrix = torch.randn(vectors.shape[1],32,generator=random)
            values = torch.nn.functional.normalize(vectors,dim=1)@matrix
            if not torch.isfinite(values).all():
                raise ValueError('nonfinite activations')
            projections.extend((values*32).round().clamp(-127,127).int().tolist())
            del out,states
            if offset%32==0:
                print('read',len(outputs),flush=True)
        meta.update(tokens=total,choices=choices,torch=str(torch.__version__),
                    transformers=transformers.__version__,seconds=round(perf_counter()-start,3))
        return meta,outputs,projections


def main(name):
    prompts = [p for _,_,p in questions()]
    if name=='gemma':
        import gemma
        meta,outputs = gemma.collect(prompts)
        projections = None
    else:
        meta,outputs,projections = collect(name,prompts)
    if len(outputs)!=len(prompts) or not all(math.isfinite(x) for x in outputs):
        raise ValueError('incomplete answers')
    payload = dict(name=name,meta=meta,questions=signature(),deltas=[round(float(v),6) for v in outputs],
                   projections=projections)
    raw = json.dumps(payload,allow_nan=False,sort_keys=True,separators=(',',':'))+'\n'
    Path(name+'.json').write_bytes(raw.encode())
    print('META',json.dumps(meta,sort_keys=True),flush=True)
    for i in range(0,len(raw),2500):
        print('PT12CAP',raw[i:i+2500].rstrip('\n'),flush=True)
    print('PT12HASH',sha256(raw.encode()).hexdigest(),flush=True)


if __name__=='__main__':
    main(sys.argv[1])
