"""Exploratory counterfactual routing, requiring no verification of new words."""
from collections import Counter
import json
from pathlib import Path
import sys
import exam
from vibeweights import forage12 as f
import study as s
import transfer
import history

ROOT = Path(__file__).resolve().parent


def freeze(hosts):
    cases = {}
    for task,pool in s.POOLS.items():
        for n in (0,4,8,12):
            own = f.add({},exam.SEED[task][:n])
            for name,answers in hosts.items():
                sample = history.probe(own,pool,lambda x:answers[task,x])
                for limit in (8,24):
                    words = [x for x,_ in sample['pairs']] if limit==8 else pool
                    pairs = [(x,answers[task,x]) for x in words]
                    personal = [(x,f.predict(own,x)) for x in words]
                    new = [(x,y) for (x,y),(_,p) in zip(pairs,personal,strict=True) if p!=y]
                    trial = f.add(own,pairs)
                    cases[f'{task}/{name}/{n}/{limit}'] = dict(
                        own=own,trial=trial,local=f.add(own,new),rehearsal=f.add(own,personal),
                        choice={'margin':[0,0,0,1,1]})
    return cases


def choose(pupil,teacher_lesson,self_lesson):
    return pupil if teacher_lesson==self_lesson else teacher_lesson


def run(hosts):
    outputs = transfer.cold(freeze(hosts))
    summary = {}
    records = {}
    for key,out in outputs.items():
        task,name,n,limit = key.split('/')
        scores = {}
        for own,y,auto,margin,partial,(_,label) in zip(out['own'],out['trial'],out['rehearsal'],
                  out['margin'],out['local'],exam.TEST[task],strict=True):
            for method,p in dict(keep=own,all=y,margin=margin,disagreements=partial,
                                 novelty=choose(own,y,auto),both=choose(own,margin,auto)).items():
                stats = dict(right=int(p==label),gain=int(p==label and own!=label),
                             loss=int(p!=label and own==label))
                scores.setdefault(method,Counter()).update(stats)
                for band in (limit,limit+('/prior' if int(n) else '/empty')):
                    summary.setdefault(band,{}).setdefault(method,Counter()).update(stats)
        records[key] = scores
    for band,data in summary.items():
        if not band.endswith('/empty'):
            print(band,[(k,list(v.values())) for k,v in data.items()])
    return dict(records=records,summary=summary)


if __name__=='__main__':
    data = f.encode(run(s.source()))+b'\n'
    path = ROOT/'novelty.json'
    if sys.argv[1:]==['--record']:
        path.write_bytes(data)
    elif data!=path.read_bytes():
        raise ValueError('changed results')
