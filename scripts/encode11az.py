"""Run the pinned donor once. No test labels, next-token sampling or code from the donor."""
import numpy as np
from pathlib import Path
import json,time,sys
from tokenizers import Tokenizer
from vibeweights.qwen11az import Qwen,acquire,REV,FILES

root=Path('source')
out=Path('probes')
out.mkdir(exist_ok=True)
acquire(root)
q=Qwen(root)
tokenizer=Tokenizer.from_file(str(root/'tokenizer.json'))
corpus=json.loads(Path('docs/evidence/pt11/weights11az/questions.json').read_text())
texts=sum(corpus.values(),[])
rows=[]
for t in texts:
    ids=tokenizer.encode(t,add_special_tokens=False).ids
    rows.append(ids+[151645])
unique=np.unique(np.concatenate(rows))
info=dict(rev=REV,files=FILES,parameters=q.count,tensors=len(q.map),texts=len(rows),
          tokens=sum(map(len,rows)),distinct=len(unique),sample=rows[0])
print(info,flush=True)
(out/'source.json').write_text(json.dumps(info,indent=1)+'\n')
(out/'rows.json').write_text(json.dumps(rows)+'\n')
np.savez_compressed(out/'weights.npz',ids=unique,w=q.get('embed_tokens',unique))
# All entries are kept independent under the causal mask.
t=time.perf_counter()
result=q.forward(rows,trace=True)
print('elapsed',time.perf_counter()-t,flush=True)
np.savez_compressed(out/'signals.npz',**result)
