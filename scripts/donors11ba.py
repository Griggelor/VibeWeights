"""Generate offline teaching arrays only. No evaluation texts or answer keys."""
from pathlib import Path
import numpy as np
import json,sys,subprocess
from vibeweights.language11az import fit,scores,average
from vibeweights.qwen11az import Qwen,REV,FILES,acquire,digest
from tokenizers import Tokenizer
D=Path('docs/evidence/pt11/assimilation11ba')
Z=D.parent/'weights11az'
load=lambda p:json.loads(p.read_text(encoding='utf-8'))
E5='fd1525a9fd15316a2d503bf26ab031a61d056e98'
E5HASH='1a55775f53449dac10a2bcbc312469fac40b96d53198c407081a831f81c98477'


def qwen(root,docs):
    acquire(root)
    q=Qwen(root)
    tokenizer=Tokenizer.from_file(str(root/'tokenizer.json'))
    rows=[tokenizer.encode(t,add_special_tokens=False).ids+[151645] for t in docs]
    ix=np.unique(np.concatenate(rows))
    raw=average(rows,ix,q.get('embed_tokens',ix))
    old=Path('probes/signals.npz')
    if old.exists():
        assert load(old.parent/'source.json')['rev']==REV and load(old.parent/'rows.json')[:300]==rows[:300]
        with np.load(old,allow_pickle=False) as data:
            full=np.vstack([data['final'][:300],q.forward(rows[300:],save=(),trace=True)['final']])
    else:
        full=q.forward(rows,save=(),trace=True)['final']
    return full,raw,dict(revision=REV,files=FILES,params=q.count)


def e5(root,docs):
    import torch
    from transformers import AutoModel
    root.mkdir(exist_ok=True)
    info={}
    for name in ['config.json','model.safetensors','tokenizer.json']:
        p=root/name
        url='https://huggingface.co/intfloat/multilingual-e5-small/resolve/'+E5+'/'+name
        subprocess.run(['curl','-fsSL','--retry','3','--max-time','360','-o',str(p),url],check=True)
        info[name]=digest(p)
    if info['model.safetensors']!=E5HASH:
        raise ValueError('Unexpected E5 revision')
    enc=Tokenizer.from_file(str(root/'tokenizer.json'))
    enc.no_padding()
    m=AutoModel.from_pretrained(root,trust_remote_code=False,local_files_only=True,use_safetensors=True).eval()
    raw,full=[],[]
    with torch.inference_mode():
        for i in range(0,len(docs),24):
            rows=[enc.encode('query: '+t).ids for t in docs[i:i+24]]
            length=max(map(len,rows))
            ids=torch.tensor([v+[0]*(length-len(v)) for v in rows])
            mask=(torch.arange(length)[None,:]<torch.tensor(list(map(len,rows)))[:,None]).long()
            h=m(input_ids=ids,attention_mask=mask).last_hidden_state
            full.extend(((h*mask[:,:,None]).sum(1)/mask.sum(1,keepdim=True)).numpy())
            w=m.get_input_embeddings().weight
            raw.extend(w[v[1:-1]].mean(0).numpy() for v in rows)
    return np.array(full),np.array(raw),dict(revision=E5,files=info,params=sum(p.numel() for p in m.parameters()))


def produce(name):
    old=load(Z/'lessons.json')
    quantum=load(D/'quantum.json')
    train=load(Z/'questions.json')['train']+[t for q in quantum for t in q[1:4]]
    pool=sum(load(D/'pool.json').values(),[])+[t for q in quantum for t in q[4:]]
    labels=old['groups']+[len(old['sources'])+i for i in range(len(quantum)) for _ in range(3)]
    y=np.eye(max(labels)+1)[labels]
    n=len(train)
    assert (n,len(pool))==(336,120)
    full,raw,info={'qwen':qwen,'e5':e5}[name](Path(name),train+pool)
    out={}
    for key,x in [('context',full),('weights',raw)]:
        # Fixed leave-out calibration on the original German lessons. No test cases.
        valid=np.arange(n)%5==0
        pred=scores(x[:n][valid],fit(x[:n][~valid],y[~valid]))
        info[key]=[int((pred.argmax(1)==y[valid].argmax(1)).sum()),int(valid.sum())]
        out[key]=scores(x[n:],fit(x[:n],y))
    info['pool']=len(pool)
    info['input']={p.name:digest(p) for p in (Z/'lessons.json',Z/'questions.json',D/'pool.json',D/'quantum.json')}
    dest=Path('teaching')
    dest.mkdir(exist_ok=True)
    # Only the teacher's 50-way scores. No tokenizer, original vectors or weights retained.
    doc=dict(info=info,**{k:np.round(v,7).tolist() for k,v in out.items()})
    (dest/(name+'.json')).write_text(json.dumps(doc,separators=(',',':'),allow_nan=False)+'\n')
    print(info)


if __name__=='__main__':
    produce(sys.argv[1])
