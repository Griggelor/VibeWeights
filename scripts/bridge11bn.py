"""Cost of twelve simulated confirmations. Ground truth stays in this evaluator."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import random
import shutil
import subprocess
import sys
import tempfile

from compile11bn import ROOT,TEST,material
from vibeweights import bridge11bn as api


def truth(rows,anchors):
    return {lang+row[key]:('de'+row['de'] if 'de'+row['de'] in anchors else None)
            for row in rows for lang,key in [('en','en'),('fr','fr'),('it','it'),('en','alias')]
            if key in row}


def restart(graph,lessons,keys):
    with tempfile.TemporaryDirectory() as td:
        folder=Path(td)
        shutil.copyfile(api.__file__,folder/'bridge.py')
        (folder/'input').write_bytes(api.canonical({'graphs':{'local':graph}}))
        def run(args,commands):
            proc=subprocess.run([sys.executable,'-IB','bridge.py','input','--anchors','local',*args],
                cwd=td,check=True,timeout=30,input=b''.join(api.canonical(row)+b'\n' for row in commands),
                capture_output=True)
            data=[json.loads(line) for line in proc.stdout.splitlines()]
            if len(data)!=len(commands) or any('error' in row for row in data):
                raise AssertionError('CLI protocol')
            return data
        run(['--save','memory'],[dict(op='teach',key=k,target=v,revision=i)
                                 for i,(k,v) in enumerate(lessons)])
        data=run(['--resume','memory'],[dict(op='read',key=k) for k in keys])
        return [r['candidate'] for r in data],(folder/'memory').stat().st_size


def observe(model,mode,limit,answer):
    candidates=sorted(k for k in model.nodes if k.startswith('en'))
    if type(mode) is int:
        order=random.Random(mode).sample(candidates,limit)
    elif mode=='margin':
        order=sorted(candidates,key=lambda k:model.nodes[k]['margin'])[:limit]
    elif mode!='target':
        raise ValueError('bad selection rule')
    lessons=[]
    for i in range(limit):
        key=model.ask() if mode=='target' else order[i]
        if key is None:
            raise AssertionError('unmatched budget')
        response=answer(key)
        model.revise(key,response,model.revision)
        lessons.append((key,response))
    if len(set(k for k,_ in lessons))!=limit:
        raise AssertionError('repeated lesson')
    return lessons


def run(graph,rows):
    baseline=api.Bridge(graph)
    actual=truth(rows,baseline.anchors)
    if set(actual)!=set(baseline.nodes):
        raise ValueError('different samples')
    keys=sorted(k for k in actual if not k.startswith('en'))
    def guesses(model):
        return [model.read(k)['candidate'] for k in keys]
    before=guesses(baseline)
    def score(predictions,budget,record=True):
        wrong=miss=gain=lost=0
        for key,p,b in zip(keys,predictions,before,strict=True):
            target=actual[key]
            wrong+=int(p is not None and p!=target)
            miss+=int(p is None and target is not None)
            gain+=int(p==target and b!=target)
            lost+=int(b==target and p!=target)
        row=dict(wrong=wrong,missed=miss,correct=len(keys)-wrong-miss,gained=gain,lost=lost,
                 budget=budget,costs=[budget+miss+w*wrong for w in (2,5,10)])
        if record:
            row['predictions']=predictions
        return row
    report={'mutual':score(before,0)}
    for arm in ('raw','learned'):
        report[arm]=score([baseline.nodes[k][arm] for k in keys],0)
    def ask(key):
        if not key.startswith('en'):
            raise ValueError('only English questions')
        return actual[key]
    for arm in ('target','margin'):
        reader=api.Bridge(graph)
        lessons=observe(reader,arm,12,ask)
        pred=guesses(reader)
        report[arm]=dict(**score(pred,12),questions=[k for k,_ in lessons])
        if arm=='target':
            after,size=restart(graph,lessons,keys)
            if after!=pred:
                raise AssertionError('isolated process mismatch')
            # Incorrect advice, correction, and withdrawal of one independent source.
            key,label=lessons[0]
            fake=next(x for x in reader.anchors if x!=label)
            reader.revise(key,fake,reader.revision)
            changed=[k for k,a,b in zip(keys,guesses(reader),pred) if a!=b]
            if set(changed)!=set(reader.links[key]):
                raise AssertionError('wrong correction scope')
            reader.revise(key,label,reader.revision)
            if guesses(reader)!=pred:
                raise AssertionError('correction drift')
            reader.revise(key,None,reader.revision,forget=True)
            residual,n=restart(graph,lessons[1:],keys)
            if guesses(reader)!=residual:
                raise AssertionError('lesson survived revocation')
            restored=api.Bridge.restore(graph,reader.snapshot())
            if guesses(restored)!=residual:
                raise AssertionError('restart resurrected lesson')
            report[arm].update(restarted=len(after),memory_bytes=size,corrected=changed,
                               withdrawn=len(residual),after_withdrawal=score(residual,11,False))
    random_runs=[]
    for seed in range(64):
        reader=api.Bridge(graph)
        observe(reader,121500+seed,12,ask)
        random_runs.append(score(guesses(reader),12,False))
    avg=[sum(r['costs'][j] for r in random_runs)/64 for j in range(3)]
    result=report['target']['costs'][1]
    return dict(arms=report,random=random_runs,random_mean=avg,keys=keys,
                random_at_least_as_good=sum(r['costs'][1]<=result for r in random_runs),
                passed=result<min(avg[1],*(r['costs'][1] for k,r in report.items() if k!='target')))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('table',type=Path)
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    material()
    raw=args.table.read_bytes()
    record=json.loads(raw,object_pairs_hook=api.unique)
    if record['test']!=TEST or set(record['graphs'])!={'40','60','80'}:
        raise ValueError('invalid study')
    rows=json.loads((ROOT/'tests/hidden11bn.json').read_bytes())
    studies={}
    for n,g in record['graphs'].items():
        if sorted('de'+r['de'] for r in rows[:int(n)])!=g['anchors']:
            raise ValueError('anchor mismatch')
        r=run(g,rows)
        studies[n]=r
        print(n,r['passed'],{k:v['costs'] for k,v in r['arms'].items()},r['random_mean'])
    with args.out.open('x') as out:
        json.dump(dict(table=sha256(raw).hexdigest(),studies=studies),out,
                  allow_nan=False,separators=(',',':'))
        out.write('\n')
