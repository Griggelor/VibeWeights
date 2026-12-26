"""Paired, partial misalignment at three intensities, after the full swap study."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from types import SimpleNamespace
import numpy as np
from pairguard11bm import interventions
from voices11bm import split, train, material
from vibeweights import crossmodal11bm as cm
from vibeweights.voices11bm import choose
from vibeweights.pairguard11bm import conflicts, guarded
from vibeweights.pocket11bm import Pocket
from vibeweights.sensor11bm import unpack


def suppress(eyes,ears):
    if (eyes.shape!=ears.shape or eyes.ndim!=2 or eyes.shape[1]!=10
            or not all(np.isfinite(v).all() and (v>=0).all() and np.allclose(v.sum(1),1.)
                       for v in (eyes,ears))):
        raise ValueError('incompatible sensor votes')
    skipped = (ears.max(1)>=.95)&(eyes.argmax(1)!=ears.argmax(1))
    filtered = eyes.copy()
    filtered[skipped] = .1
    return filtered,int(skipped.sum())


def variant(pocket,audio,images,reserve):
    ear = pocket._sensors['speech']
    eyes = pocket._sensors['digits'].scores(images)
    ears = ear.scores(audio)
    if conflicts(eyes,ears):
        return ear,0,0
    votes,n = suppress(eyes,ears)
    trained,_ = cm._fit(ear,audio[:200],votes[:200].argmax(1),votes[:200].max(1)>=.95,True)
    result,decision = choose(ear,trained,reserve,audio[200:],votes[200:])
    return result,decision['quarters'],n


def mix(clean,changed,indices,k):
    if k not in (1,3,5) or sorted(indices)!=list(range(300)):
        raise ValueError('incorrect dose or split')
    j = indices%30
    mask = (j<2*k)|((j>=20)&(j<20+k))
    out = np.where(mask[:,None],changed,clean)
    for segment,n in [(slice(0,200),4*k),(slice(200,300),2*k)]:
        a,b = out[segment],clean[segment]
        if (np.any(a!=b,axis=1).sum()!=n or
                {r.tobytes() for r in a}!={r.tobytes() for r in b}):
            raise AssertionError('unpaired images')
    return out


def evaluate(data,model,reference):
    x,bank = material(data)
    digits = Pocket.load(model)._sensors['digits']
    rows = []
    for ref in reference['runs']:
        seed = ref['seed']
        training,reserve,old,target,new = split(x,seed-1)
        init,rng = map(np.random.default_rng,np.random.SeedSequence(seed).spawn(2))
        source = train(*training,seed,init)
        if sha256(source).hexdigest()!=ref['source_sha256']:
            raise AssertionError('model changed')
        ear = unpack(source)
        pocket = SimpleNamespace(_sensors={'digits':digits,'speech':ear})
        cases = interventions(target,bank,rng)
        _,audio,clean = next(cases)
        by_audio = {r.tobytes():i for i,r in enumerate(target[0])}
        indices = np.array([by_audio[r.tobytes()] for r in audio])
        test = np.vstack([new[0],old[0]])
        y = np.r_[new[1],old[1]]
        base = ear.scores(test).argmax(1)==y
        def compare(pictures,k,pair):
            first,d = guarded(pocket,audio,pictures,reserve)
            second,q,skipped = variant(pocket,audio,pictures,reserve)
            if not k and sha256(cm.encode(first)).hexdigest()!=ref['results']['paired_select']['sha256']:
                raise AssertionError('clean control changed')
            masks = [np.arange(len(y))<200,np.arange(len(y))>=200]
            masks += [m&np.isin(y,pair) for m in masks]
            for arm,candidate,step,count in [(0,first,d['quarters'],0),(1,second,q,skipped)]:
                right = candidate.scores(test).argmax(1)==y
                row = [seed,k,*pair,arm,step,count]
                for mask in masks:
                    row.extend([int((mask&right&~base).sum()),int((mask&~right&base).sum())])
                rows.append(row)
        compare(clean,0,[-1,-1])
        for pair,_,changed in cases:
            for k in (1,3,5):
                compare(mix(clean,changed,indices,k),k,pair)
    return rows


def summary(rows):
    a = np.array(rows)
    totals = {}
    for k in (0,1,3,5):
        stats = []
        for arm in (0,1):
            b = a[(a[:,1]==k)&(a[:,4]==arm)]
            if len(b)!=(270 if k else 6):
                raise AssertionError('missing runs')
            item = dict(steps=int((b[:,5]>0).sum()),skipped=int(b[:,6].sum()))
            for i,key in enumerate(('new','old','new_pair','old_pair')):
                wins,loss = b[:,7+2*i:9+2*i].T
                item[key] = dict(gained=int(wins.sum()),lost=int(loss.sum()),
                                 net=int((wins-loss).sum()),hurt=int((loss>wins).sum()),
                                 some_loss=int((loss>0).sum()))
            stats.append(item)
        totals[k] = stats
    passed = (totals[0][1]['new']['net']>=.9*totals[0][0]['new']['net'] and
              all(totals[k][1]['new_pair']['hurt']<totals[k][0]['new_pair']['hurt']
                  for k in (1,3,5)))
    return dict(passed=passed,totals=totals,
                columns='seed tenths i j variant quarters skipped new+ new- old+ old- newPair+ newPair- oldPair+ oldPair-',
                rows=rows)


if __name__=='__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--data',type=Path,default=Path('data'))
    p.add_argument('--model',type=Path,default=Path('tmp/bm/pocket/model.vwp'))
    p.add_argument('--voices',type=Path,default=Path('tmp/bm/voices.json'))
    p.add_argument('--out',type=Path,default=Path('tmp/bm/partial.json'))
    args = p.parse_args()
    result = summary(evaluate(args.data,args.model,json.loads(args.voices.read_bytes())))
    with args.out.open('x') as out:
        json.dump(result,out,separators=(',',':'),allow_nan=False)
        out.write('\n')
    print(result['passed'],result['totals'])
