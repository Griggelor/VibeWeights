"""Export a compact input lexicon and separate readout for optional full inference."""
from pathlib import Path
import numpy as np
import json,shutil,sys
from vibeweights.language11az import fit,average,scores,Tokens
from vibeweights.qwen11az import Qwen,acquire
ROOT=Path(__file__).resolve().parents[1]
D=ROOT/'docs/evidence/pt11/weights11az'


def quantize(w):
    scale=np.maximum(abs(w).max(1,keepdims=True),1.e-12)/127
    return np.rint(w/scale).astype('i1'),scale.astype('f')


def project(probes,root,dest):
    dest.mkdir(exist_ok=True,parents=True)
    acquire(root)
    q=Qwen(root)
    lessons=json.loads((D/'lessons.json').read_text(encoding='utf-8'))
    sources=lessons['sources']
    y=np.eye(len(sources))[lessons['groups']]
    n=len(y)
    rows=json.loads((probes/'rows.json').read_text())[:n]
    codec=Tokens(root/'tokenizer.json')
    assert [codec.encode(t) for t in json.loads((D/'questions.json').read_text(encoding='utf-8'))['train']]==rows
    ids=np.unique(np.concatenate(rows))
    raw=average(rows,ids,q.get('embed_tokens',ids))
    with np.load(probes/'signals.npz',allow_pickle=False) as data:
        final=data['final'][:n].copy()
    f,g=fit(final,y)
    # Token lookup stores projected scores only. The common positive norm
    # after pooling cancels in the argmax. No test phrases needed.
    mean,head=fit(raw,y)
    count=q.map['embed_tokens.weight'][2][0]
    table=np.empty((count,len(sources)),'f')
    for start in range(0,count,2048):
        ix=np.arange(start,min(start+2048,count))
        table[ix]=(q.get('embed_tokens',ix)-mean)@head
    codes,scale=quantize(table)
    np.savez_compressed(dest/'routes.npz',sources=np.array(sources),codes=codes,scale=scale,
                        mean=f.astype('f'),head=g.astype('f'))
    shutil.copyfile(root/'tokenizer.json',dest/'tokenizer.json')
    print(count,table.shape,head.shape,(dest/'routes.npz').stat().st_size)


if __name__=='__main__':
    project(*map(Path,sys.argv[1:]))
