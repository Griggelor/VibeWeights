"""Reopen all eight original endpoints and the four later readers, without fitting."""
import argparse
import json
from pathlib import Path
import numpy as np
from later11au import Bank, Course, EVIDENCE, Readers, read, require, SEEDS, assess
from campus11au import digest


def verify(root,more,write_control=False):
    bank=Bank(root/'material.npz')
    new=Bank(root/'later.npz')
    manifest=json.loads((EVIDENCE/'sources.json').read_text())
    require(bank.hashes==dict(manifest['digest']),'media hash mismatch')
    vocab=json.loads((root/'vocab.json').read_text())
    from hashlib import sha256
    for i,expected in manifest['vocab']:
        require(sha256(json.dumps(vocab['words'+str(i)]).encode()).hexdigest()==expected,'vocabulary changed')
    control=[]
    for i,seed in enumerate(SEEDS):
        run=json.loads((EVIDENCE/f'line{seed}.json').read_text())
        folder=root/f'pupil-{i}'
        for mode in ('free','cycle'):
            info=json.loads((folder/f'{mode}-16384.json').read_text())
            state,=[s for s in run['state'] if s['mode']==mode]
            require(info['token']==state['token'] and info['seed']==seed,'wrong endpoint')
            pupil=Course.resume(bank,folder/info['file'],info['token'])
            require(pupil.exam()==info['exams'][-1],'delayed exam mismatch')
            require(pupil.plan.t==16384 and digest(pupil.plan.record)==state['trace'],'agenda mismatch')
            for _ in range(16):
                pupil.step()
        follow=json.loads((EVIDENCE/f'further{seed}.json').read_text())
        meta,a=read(more/f'further{seed}.npz',follow['token'])
        require(meta['parent']==run['check'][0]['token'] and meta['source']==new.key,'wrong continuation')
        report={}
        for name in new.train:
            reader=Readers.load(name,a)
            report[name]={}
            for tag,source in [('prior',bank),('later',new)]:
                x,y=source.test[name]
                x=source.encode(name,x)
                require(reader.exam(x,y)==follow['results'][name][tag],'reader drift')
                # Exploratory control: every individual reader separately.
                report[name][tag]=[assess(net.scores(x),y) for net in reader.nets]
        control.append(dict(seed=seed,report=report))
    path=EVIDENCE/'individual.json'
    if write_control:
        with path.open('x') as out:
            json.dump(control,out,indent=2)
            out.write('\n')
    else:
        require(json.loads(path.read_text())==control,'individual reader drift')
    print('All eight school endpoints and all four continued readers verified.')


if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('root',type=Path)
    args.add_argument('more',type=Path)
    args.add_argument('--record',action='store_true')
    p=args.parse_args()
    verify(p.root,p.more,p.record)
