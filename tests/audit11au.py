"""Read-only accounting checks. Full numerical replay is in scripts/verify11au.py."""
import json
from life11as import require, digest, DEST
from later11au import EVIDENCE, SEEDS, DATA
from campus11au import STEPS,BATCH
import numpy as np


def read(name,root=EVIDENCE):
    return json.loads((root/(name+'.json')).read_text())


def audit():
    sources=read('sources')
    later=read('later')
    lectures=sources['lecture']+later['later']
    require(len({r['sha'] for r in lectures})==len(lectures)==72,'duplicate lecture')
    require(sum(r['split']=='train' for r in lectures)==55,'split')
    require(len(set(r[3] for r in sources['film']))==9,'recording overlap')
    sizes={(s,t):n for s,t,n,*_ in sources['bank']}
    extra={(s,t):n for s,t,n,*_ in later['bank']}
    for index,s in enumerate(SEEDS):
        line=read(f'line{s}')
        require(line['core'][0]==next(v for v in read('core',DEST) if v['seed']==s),'core')
        require(line['source']==[digest(dict(sources['digest']))],'material')
        for mode in ('free','cycle'):
            state,=[v for v in line['state'] if v['mode']==mode]
            require(state['seed']==s and state['parent']==digest(read(f'line{s}',DATA)),'parent')
            exams=[v for v in line['exam'] if v['mode']==mode]
            require([v['t'] for v in exams]==[0,1024,4096,8192,STEPS],'checkpoints')
            for e in exams:
                require(sum(e['visits'].values())==e['t'],'budget')
                require(sum(e['history'][k][-1] for k in range(2))==2560,'return budget')
                for k,r in e['media'].items():
                    require(r['n']==sizes[k,'test'] and r['unique']<=sizes[k,'train'],'usage')
                    require(np.sum(list(r['by_group'].values()),0).tolist()==[r['correct'],r['n']],'totals')
                    require(0<=r['correct']<=r['top5']<=r['n'],'accuracy')
                    require(r['reviews']+r['unique']<=e['visits'][k]*BATCH,'practice count')
            if mode=='free':
                require(line['check'][0]['token']==state['token'],'wrong attachment')
        future=read(f'further{s}')
        require(future['parent']==line['check'][0]['token'],'wrong continuation')
        for k,r in future['results'].items():
            require(r['examples']==extra[k,'train'] and abs(sum(r['weights'])-1)<1.e-9,'new teaching')
            require(r['later']['adaptive'][1]==extra[k,'test'],'new exam')
            require(r['prior']['last'][0]==line['sleep'][0]['scores'][k]['before'][0]+
                    line['sleep'][0]['scores'][k]['before'][1],'old test drift')
    print('PT11AU schools, protected states, source splits and later exams verified')


if __name__=='__main__':
    audit()
