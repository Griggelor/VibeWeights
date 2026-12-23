"""Audit all local states or replay one trajectory independently against published seals."""
import argparse
import json
from pathlib import Path
import numpy as np
from ground11av import HERE, SEEDS, STEPS, Student, Material, require, run, seal, final
from continue11av import Extension, EXTEND, check, extend


def verify(root,index,kinds):
    d=Material(root,index)
    ref=json.loads((HERE/f'{d.seed}-free-{STEPS}.json').read_text())
    for k in kinds:
        follow=k in ('regular','credit')
        expected=STEPS+EXTEND if follow else STEPS
        folder=root/('extra' if follow else 'run')
        base=f'{d.seed}-{k}-{expected}'
        r=json.loads((HERE/f'{base}.json').read_text())
        local=json.loads((folder/f'{base}.json').read_text())
        require(all(r[t]==local[t] for t in r if t not in ('seconds','bytes')),'report drift')
        if follow:
            p=Extension.load(d,folder/r['file'],r['token'])
            require(p.parent==ref['token'] and p.kind==k,'wrong extension')
            report=check(p)
        else:
            p=Student.restore(d,folder/r['file'],r['token'])
            require(p.mode==k and r['lineage']==d.lineage,'wrong parent')
            report=final(p)
        require(p.t==expected and report==r['end'],'exam replay')
        require(not set(d.ids[1]).intersection(p.context.memory),'exam leakage')
        require(np.array_equal(p.ops.w[:len(d.w)],d.w),'frozen weights')
        for _ in range(32):
            p.step()
        require(seal(*p.export())==r['next'],'next lessons diverged')
        print(base,'verified',flush=True)


if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('root',type=Path)
    args.add_argument('--replay-one',action='store_true')
    opt=args.parse_args()
    if opt.replay_one:
        data=Material(opt.root,0)
        run(data,'free',opt.root/'run',STEPS)
        extend(data,opt.root,opt.root/'extra','credit')
        verify(opt.root,0,['free','credit'])
    else:
        for index in range(len(SEEDS)):
            verify(opt.root,index,['free','cycle','credit','regular'])
