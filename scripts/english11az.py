"""One additional English wording per original exercise family, after freezing the export."""
import json
from pathlib import Path
import numpy as np
from vibeweights.language11az import Adapter,average,scores,fit
from vibeweights.qwen11az import Qwen,acquire
from vibeweights.transfer11ax import kernel,beliefs
from tokenizers import Tokenizer
root=Path('.')
d=root/'docs/evidence/pt11/weights11az'
load=lambda f:json.loads(f.read_text(encoding='utf-8'))
questions=load(d/'english.json')
lessons=load(d/'lessons.json')
docs=load(d/'questions.json')['train']
labels=np.array(lessons['groups'])
y=np.eye(len(lessons['sources']))[labels]
texts=list(questions.values())
a=Adapter(root)
acquire(root/'qwen4b')
q=Qwen(root/'qwen4b')
codec=Tokenizer.from_file('qwen4b/tokenizer.json')
rows=[a.codec.encode(t) for t in docs+texts]
assert all(codec.encode(t,add_special_tokens=False).ids+[151645]==r for t,r in zip(docs+texts,rows))
v=q.forward(rows[len(docs):],save=())['final']
full=scores(v,a.head).argmax(1)
local=beliefs(kernel(docs,texts),labels,y.shape[1]).argmax(1)
compact=np.array([a.sources.index(a.choose(t,'compact')) for t in texts])
# Refit a readout after destroying the row semantics while retaining exact overlap.
rng=np.random.default_rng(11663)
ids=np.unique(np.concatenate(rows))
w=q.get('embed_tokens',ids)
def predict(w):
    x=average(rows,ids,w)
    return scores(x[len(docs):],fit(x[:len(docs)],y)).argmax(1)
raw=predict(w)
broken=np.stack([predict(rng.permutation(w)) for _ in range(32)])
# Reveal reference labels only after all predictions.
families=load(d.parent/'transfer11ax/lessons.json')
key={t:label for t,label in zip(docs,labels)}
gold=[]
for task in questions:
    options=set(key[t] for t in families[task])
    assert len(options)==1
    gold.append(int(options.pop()))
out=dict(gold=gold)
for name,answers in dict(local=local,compact=compact,raw=raw,full=full).items():
    out[name]=dict(correct=int((answers==gold).sum()),pred=answers.tolist())
out['shuffled']=(broken==gold).sum(1).tolist()
Path('english-results.json').write_text(json.dumps(out,indent=1)+'\n')
print({k:v['correct'] for k,v in out.items() if isinstance(v,dict)},out['shuffled'])
