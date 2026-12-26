"""One local, experimental speech population. Never updates Studio or replaces files."""
import argparse
import json
from hashlib import sha256
from pathlib import Path
import numpy as np
from vibeweights.population11bn import Population
from vibeweights.ear11ay import waveform,features


def load(path):
    return Population.decode(path.read_bytes())


def describe(p):
    data=p.encode()
    return dict(heads=p.keys,bytes=len(data),sha256=sha256(data).hexdigest())


def main():
    parser=argparse.ArgumentParser()
    commands=parser.add_subparsers(dest='command',required=True)
    build=commands.add_parser('demo')
    build.add_argument('--data',type=Path,default=Path('data'))
    build.add_argument('--pocket',type=Path,default=Path('tmp/bm/pocket/model.vwp'))
    build.add_argument('--out',type=Path,required=True)
    for name in ('show','listen','forget'):
        p=commands.add_parser(name)
        p.add_argument('model',type=Path)
        if name=='listen':
            p.add_argument('wav',type=Path)
        if name=='forget':
            p.add_argument('head')
            p.add_argument('--out',type=Path,required=True)
    a=parser.parse_args()
    if a.command=='demo':
        from population11bn import run,material,Pocket
        x,bank=material(a.data)
        eyes=Pocket.load(a.pocket)._sensors['digits']
        report=run(x,bank,eyes,(0,1,2),27380,'group',.5,a.out)
        result=describe(load(a.out))
        if result['sha256']!=report['sha256']:
            raise RuntimeError('export drift')
        result['simulated_questions']=sum(h['asked'] for h in report['history'])
    else:
        p=load(a.model)
        if a.command=='forget':
            p.forget(a.head)
            with a.out.open('xb') as out:
                out.write(p.encode())
            if load(a.out).encode()!=p.encode():
                raise RuntimeError('export drift')
            result=describe(p)
        elif a.command=='listen':
            x=features(waveform(str(a.wav)))[None,:]
            pred,heads=p.predict(x)
            result=dict(suggestion=int(np.argmax(pred[0])),head=heads[0] or 'base',
                        base=int(np.argmax(p.base.scores(x)[0])))
        else:
            result=describe(p)
    print(json.dumps(result))


if __name__=='__main__':
    main()
