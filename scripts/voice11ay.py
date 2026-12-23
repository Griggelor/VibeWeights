"""Exploratory one-example correction. The recording used to teach is never graded."""
from pathlib import Path
import json
from tempfile import TemporaryDirectory
from studio11ay import Studio,ROOT,np,SEEDS,recall


def probe(root,local):
    with np.load(root/'data/speech.npz',allow_pickle=False) as d:
        x,y,keys,split=d['x'],d['y'],d['keys'],d['s']
    keep=(split==2)&(keys!='6_yweweler_1')
    groups={'six':keep&(y==6),'others':keep&(y!=6),'familiar':split==1}
    with TemporaryDirectory() as temp:
        gui=Studio(root,Path(temp))
        def grade():
            p=recall(gui.model,x)[0]
            return {k:[int(mask.sum()),int((p[mask]==y[mask]).sum())] for k,mask in groups.items()}
        out={}
        for seed in SEEDS:
            gui.load(f'{seed}-free-8192')
            before=grade()
            if not local:
                s=gui.model
                _,example=gui.audio({'sample':6})
                for _ in range(4):
                    ids=s.rng.choice(len(s.data.audio),28)
                    s.ear.learn(np.vstack([s.data.audio[ids],np.repeat(example[None,:],4,0)]),
                                np.r_[s.data.labels[ids],np.repeat(6,4)])
            else:
                gui.handle(dict(op='adapt',digit=6,sample=6,current=gui.current))
            after=grade()
            out[seed]=dict(before=before,after=after)
        return out


if __name__=='__main__':
    original=probe(ROOT,False)
    assert json.loads(json.dumps(original))==json.loads((ROOT/"docs/evidence/pt11/studio11ay/voice.json").read_text())
    r=probe(ROOT,True)
    print(r)
    for k in ('six','others','familiar'):
        print(k,[np.sum([v[t][k] for v in r.values()],0) for t in ('before','after')])
    (ROOT/'docs/evidence/pt11/studio11ay/personal.json').write_text(json.dumps(r,indent=1)+'\n')
