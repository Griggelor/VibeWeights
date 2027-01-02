"""Top-1 completion through first word, at most six tokens. Pinned public models."""
import hashlib
import json
from pathlib import Path
import re
import sys
import tempfile
from time import perf_counter

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import lessons
sys.path.insert(0,str(ROOT.parent/'growth'))
import capture


def generate(name,prompts):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    import transformers
    torch.set_num_threads(3)
    with tempfile.TemporaryDirectory() as work,torch.inference_mode():
        root = Path(work)
        meta = capture.prepare(name,root)
        tok = AutoTokenizer.from_pretrained(root,local_files_only=True,trust_remote_code=False)
        model = AutoModelForCausalLM.from_pretrained(root,local_files_only=True,
                trust_remote_code=False,dtype=torch.float32,use_safetensors=True).eval()
        outputs = []
        total = 0
        start = perf_counter()
        for i in range(0,len(prompts),8):
            batch = [tok.encode(x,add_special_tokens=False) for x in prompts[i:i+8]]
            total += sum(map(len,batch))
            width = max(map(len,batch))
            tokens = torch.tensor([[0]*(width-len(v))+v for v in batch])
            mask = torch.tensor([[0]*(width-len(v))+[1]*len(v) for v in batch])
            out = model.generate(input_ids=tokens,attention_mask=mask,max_new_tokens=6,
                    do_sample=False,num_beams=1,pad_token_id=0,use_cache=True)
            outputs.extend(tok.batch_decode(out[:,width:],skip_special_tokens=True))
        meta.update(tokens=total,transformers=transformers.__version__,torch=str(torch.__version__),
                    seconds=round(perf_counter()-start,3))
        return meta,outputs


def first(s):
    m = re.match(r"^[ \t]*([a-zA-Z]+)(?=[\s.,!?;:]|$)",s)
    return m[1].lower() if m else ''


if __name__=='__main__':
    name = sys.argv[1]
    inputs = [p for _,_,p in lessons.prompts()]
    if name=='gemma':
        import free_gguf
        meta,outputs = free_gguf.collect(inputs)
    else:
        meta,outputs = generate(name,inputs)
    if len(outputs)!=len(inputs):
        raise ValueError('incomplete')
    data = dict(name=name,meta=meta,signature=lessons.signature(),words=list(map(first,outputs)))
    raw = json.dumps(data,sort_keys=True,allow_nan=False,separators=(',',':'))+'\n'
    Path(name+'.json').write_bytes(raw.encode())
    for i in range(0,len(raw),1800):
        print('N6CAP',raw[i:i+1800].rstrip('\n'),flush=True)
    print('N6HASH',hashlib.sha256(raw.encode()).hexdigest(),flush=True)
