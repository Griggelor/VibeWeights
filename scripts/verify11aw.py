"""Numerically verify published endpoints. Check earlier PT11AV skills independently."""
from pathlib import Path
import argparse
import json
import numpy as np
from continue11av import Extension,check
from ground11av import Material
from worksheet11aw import Pupil,exam,shuffle_schedule,AV,HERE,SEEDS,Leaves,read,seal,require


def old_scores(r):
    school=r['school']
    rows=school['rows']
    return [school['digits'],sum(v['known'] for v in rows.values()),sum(v['new'] for v in rows.values()),
            sum(v['new'] for v in r['additional'].values()),
            sum(t['scores']['mix'][0] for t in r['lectures']['tests'])]


def verify(root,bank,i,folder,record=False):
    seed=SEEDS[i]
    parent=json.loads((AV/f'{seed}-credit-40960.json').read_text())
    d=Material(root,i)
    path=root/'extra'/parent['file']
    old=Extension.load(d,path,parent['token'])
    require(check(old)==parent['end'],'parent changed')
    reference=old_scores(parent['end'])
    results=dict(parent=reference)
    for mode,n in [('free',16384),('timing',16384),('broken',2048)]:
        base=f'{seed}-{mode}-{n}'
        ref=json.loads(((folder if record else HERE)/(base+'.json')).read_text())
        p=Pupil.restore(root,i,bank,folder/ref['file'],ref['token'])
        require(p.mode==mode and p.t==n and p.parent==parent['token'],'wrong branch')
        require(exam(p)==ref['exam'],'different exams')
        names=[z[0][3:] for z in p.plan.record[p.begin:]]
        if mode=='free':
            original=names
            digits=seal(*p.hand.save())
        elif mode=='timing':
            require(names==shuffle_schedule(original,seed),'control stream changed')
            require(digits==seal(*p.hand.save()),'different handwriting updates')
        else:
            require(names==original[:n],'wrong prefix')
        if mode!='broken':
            replay=Extension.load(d,path,parent['token'])
            replay.hand=p.hand
            replay.ops.w=p.book.w
            replay.ops.cues=p.book.cues
            results[mode]=old_scores(check(replay))
        for _ in range(32):
            p.step()
        require(seal(*p.export())==ref['next'],'continuation drift')
        print(base,'verified',flush=True)
    require(seal(*old.export())==parent['token'],'upstream mutation')
    print(seed,results,flush=True)
    return results


if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('root',type=Path)
    a.add_argument('bank',type=Path)
    a.add_argument('folder',type=Path)
    a.add_argument('--record',action='store_true')
    a.add_argument('--index',type=int,choices=range(4))
    opt=a.parse_args()
    bank=Leaves(opt.root,opt.bank,json.loads((HERE/'leaves.json').read_text()))
    for i,seed in enumerate(SEEDS):
        if opt.index is not None and opt.index!=i:
            continue
        r=verify(opt.root,bank,i,opt.folder,opt.record)
        name='retention'+str(seed)+'.json'
        if opt.record:
            (opt.folder/name).write_text(json.dumps(r,indent=2)+'\n')
        else:
            require(json.loads((HERE/name).read_text())==r,'retention drift')
