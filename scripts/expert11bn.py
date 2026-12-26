"""Disjoint readouts on the six speaker folds. Labels enter the external scorer only."""
import argparse
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import numpy as np
from retain11bn import compare,exchange,observations
from voices11bm import split,train,material
from vibeweights import expert11bn as ex
from vibeweights.pocket11bm import Pocket
from vibeweights.sensor11bm import unpack

ARMS=('joint','half','project','expert','scrambled')


def restart(blob,x):
    worker="""
import sys
sys.path.insert(0,'.')
import numpy as np
from expert11bn import Specialist
from pathlib import Path
m=Specialist.decode(Path('student').read_bytes())
x=np.frombuffer(sys.stdin.buffer.read(),'<f8').reshape(-1,480)
sys.stdout.buffer.write(np.stack((m.scores(x),m.base.scores(x))).astype('<f4').tobytes())
"""
    with tempfile.TemporaryDirectory() as td:
        folder=Path(td)
        for name in ('expert11bn.py','sensor11bm.py','crossmodal11bm.py'):
            shutil.copyfile(Path(ex.__file__).with_name(name),folder/name)
        (folder/'student').write_bytes(blob)
        r=subprocess.run([sys.executable,'-IB','-c',worker],input=x.astype('<f8').tobytes(),
                         cwd=td,timeout=30,capture_output=True,check=True)
        return np.frombuffer(r.stdout,'<f4').reshape(2,len(x),10)


def run(x,bank,digits,ref):
    seed=ref['seed']
    training,reserve,old,target,new=split(x,seed-1)
    rng=np.random.default_rng(np.random.SeedSequence(seed).spawn(1)[0])
    source=train(*training,seed,rng)
    if sha256(source).hexdigest()!=ref['source_sha256']:
        raise RuntimeError('source drift')
    ear=unpack(source)
    pocket=SimpleNamespace(_sensors={'digits':digits,'speech':ear})
    audio,y,clean=observations(target,bank,seed+200)
    gate=ex.boundary(audio,reserve)
    rng=np.random.default_rng(180417+seed)
    shuffled=rng.permutation(np.vstack((audio,reserve)))
    noise=ex.boundary(shuffled[:len(audio)],shuffled[len(audio):])
    order=rng.permutation(700)
    test=np.vstack((new[0],old[0]))[order]
    gold=np.r_[new[1],old[1]][order]
    base=ear.scores(test)
    prior=base.argmax(1)==gold
    fresh=order<200
    rows=[]
    def trial(i,j,dose):
        indices=np.arange(len(y))
        if dose:
            gen=np.random.default_rng(np.random.SeedSequence([11,seed+200,2,i+1,j+1,dose]).spawn(1)[0])
            indices=exchange(y,i,j,dose,gen)
        _,(model,counts),(half,_),(project,_)=compare(pocket,audio,clean[indices],reserve,y)
        expert=ex.Specialist(ear,model,gate)
        control=ex.Specialist(ear,model,noise)
        if not dose:
            record=expert.encode()
            scores,rollback=restart(record,test)
            if not np.array_equal(expert.scores(test),scores) or not np.array_equal(base,rollback):
                raise AssertionError('restart or withdrawal drift')
        for k,m in enumerate((model,half,project,expert,control)):
            p=m.scores(test)
            correct=p.argmax(1)==gold
            new_losses=prior&~correct
            gains=correct&~prior
            row=[seed,dose,i,j,k,*counts[:2]]
            for subset in (fresh,~fresh):
                row.extend([int((gains&subset).sum()),int((new_losses&subset).sum()),
                            sum(int((correct[subset&(gold==c)]).sum()<prior[subset&(gold==c)].sum())
                                for c in (i,j))])
            rows.append(row)
        return expert
    clean_model=trial(-1,-1,0)
    choice=clean_model.choose(test)
    for i,j in combinations(range(10),2):
        for d in (20,40):
            trial(i,j,d)
    return rows,dict(seed=seed,active=clean_model.expert is not ear,
                     new=int(choice[fresh].sum()),old=int(choice[~fresh].sum()),
                     sha256=sha256(clean_model.encode()).hexdigest())


def aggregate(rows):
    a=np.asarray(rows)
    out={}
    for dose in (0,20,40):
        result={}
        for arm,key in enumerate(ARMS):
            chunk=a[(a[:,1]==dose)&(a[:,4]==arm)]
            if len(chunk)!=(270 if dose else 6):
                raise ValueError('incomplete trials')
            t=chunk.sum(0).tolist()
            result[key]=dict(asked=t[6],steps=int((chunk[:,5]>0).sum()),
                             new=t[7]-t[8],new_lost=t[8],new_hurt=t[9],
                             old=t[10]-t[11],old_lost=t[11],old_hurt=t[12])
        out[dose]=result
    good=all(10*t['expert']['new']>=9*t['joint']['new'] and
             4*t['expert']['old_lost']<=t['joint']['old_lost'] for t in out.values())
    return out,good and all(out[0]['expert']['new']>out[0][k]['new'] for k in ('half','project','scrambled'))


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--data',type=Path,default=Path('data'))
    parser.add_argument('--model',type=Path,default=Path('tmp/bm/pocket/model.vwp'))
    parser.add_argument('--voices',type=Path,default=Path('tmp/bm/voices.json'))
    parser.add_argument('--out',type=Path,default=Path('tmp/bn/expert.json'))
    a=parser.parse_args()
    ref=json.loads(a.voices.read_bytes())
    if any(sha256((a.data/k).read_bytes()).hexdigest()!=v for k,v in ref['files'].items()):
        raise ValueError('changed data')
    x,bank=material(a.data)
    digits=Pocket.load(a.model)._sensors['digits']
    rows,folds=[],[]
    for spec in ref['runs']:
        trial,info=run(x,bank,digits,spec)
        rows.extend(trial)
        folds.append(info)
    totals,passed=aggregate(rows)
    print(passed,totals)
    with a.out.open('x') as out:
        json.dump(dict(totals=totals,passed=passed,arms=ARMS,folds=folds,rows=rows,
                       columns='seed dose i j arm quarters asked new+ new- new_hurt old+ old- old_hurt'),
                  out,allow_nan=False,separators=(',',':'))
        out.write('\n')


if __name__=='__main__':
    main()
