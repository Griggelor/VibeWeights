"""Exploratory whole-source rejection. Reuses all JU exams, no new confirmation."""
from pathlib import Path
from random import Random
import json
import sys
import numpy as np
from vibeweights import source11jw as gate
if __package__:
    from . import partial11ju as ju
else:
    import partial11ju as ju

lab,jo = ju.lab,ju.jo
ARCHIVE = Path(__file__).resolve().parents[1]/'docs/evidence/pt11/transfer11ji'


def offer(seed,name,i,mode,native,other):
    if mode not in ('one','tenth'):
        return ju.offer(seed,name,i,mode,native,other)
    rng = Random(f'ju-map-{name}-{seed}-{i}')
    n = len(native)
    selected = 1 if mode=='one' else n//10
    labels = rng.sample(range(n),n)[:selected]
    distant = rng.sample(range(len(other)),len(other))[:n-selected]
    rows = np.zeros_like(native)
    rows[:selected] = native[labels]
    rows[selected:selected+len(distant)] = other[distant]
    truth = np.full(n,-1,dtype=np.int64)
    truth[labels] = np.arange(selected)
    return rows,truth


def school(name,seed,batch,donors,foreign,exam,gold,previous):
    local = batch[:,20:]
    own = lab.unit(lab.ridge(local))
    t,fp = gate.background(lab.unit(lab.ridge(local[:,:6])),lab.unit(lab.ridge(local[:,6:])))
    if (name,seed,t)!=(previous['dataset'],previous['seed'],previous['threshold']):
        raise ArithmeticError('different local calibration')
    base = ju.predict(exam,own)[0]==gold
    cases = {}
    for mode in ('all','half','tenth','one','alien'):
        rows,truth = zip(*(offer(seed,name,i,mode,donors[i],foreign[i]) for i in range(2)),strict=True)
        nonempty = [int(w.any(axis=1).sum()) for w in rows]
        choices = [lab.links(own,r,t)['learned'] for r in rows]
        scores = {}
        for arm in ('own','learned','quarter','present','adaptive','oracle'):
            source = truth if arm=='oracle' else choices
            picked,keep = [],[]
            for i,links in enumerate(source):
                count = int((links>=0).sum())
                ok = (arm in ('oracle','learned') or
                      (arm!='own' and gate.accept(arm,count,nonempty[i],len(links),fp)))
                keep.append(int(ok))
                picked.append(links if ok else np.full_like(links,-1))
            head = lab.combine(own,rows,picked)
            pred,ties = ju.predict(exam,head)
            correct = pred==gold
            result = dict(hits=int(correct.sum()),ties=ties,gain=int((correct&~base).sum()),
                          loss=int((base&~correct).sum()),weights=jo.stamp(head),answers=jo.stamp(pred))
            if mode in previous['cases'] and arm in ('own','learned','oracle'):
                if result!=previous['cases'][mode]['scores'][arm]:
                    raise ArithmeticError('JU outcome changed')
            used = sum(int((a>=0).sum()) for a in picked)
            right = sum(int(((a>=0)&(a==b)).sum()) for a,b in zip(picked,truth,strict=True))
            scores[arm] = dict(**result,keep=keep,used=used,right=right)
        cases[mode] = dict(nonempty=nonempty,scores=scores)
    return dict(seed=seed,dataset=name,threshold=t,false=fp,cases=cases)


def run(path):
    raw = (ARCHIVE/'ju.json').read_bytes()
    prior = json.loads(raw)['schools']
    data = ju.panels(path)
    schools = []
    for seed in range(27844,27848):
        sources = {}
        for name,(pool,_,_) in data.items():
            batch = np.stack([block[Random(f'ju-{name}-{seed}-{k}').sample(range(len(block)),32)]
                              for k,block in enumerate(pool)])
            sources[name] = batch,[lab.unit(lab.ridge(batch[:,i:i+10])) for i in (0,10)]
        for name,other in (ju.NAMES,ju.NAMES[::-1]):
            batch,donors = sources[name]
            schools.append(school(name,seed,batch,donors,sources[other][1],
                                  *data[name][1:],prior[len(schools)]))
    return dict(schema='vw-veto-1',published=0,base=jo.digest(raw),schools=schools)


if __name__=='__main__':
    if len(sys.argv)!=2:
        raise SystemExit('usage: guard11jw.py INPUT_DIRECTORY')
    print(jo.wire(run(sys.argv[1])).decode())
