"""Three sequential encounters per fresh founder, on all 20 three/three splits."""
import argparse
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import numpy as np
from inquiry11bn import observations
from voices11bm import material
from vibeweights.campus11au import Learner
from vibeweights.pocket11bm import Pocket
from vibeweights import population11bn as pop
from vibeweights.sensor11bm import assimilate,unpack


def restart(record,test):
    code="""
import sys
sys.path.insert(0,'.')
from pathlib import Path
from population11bn import Population
import numpy as np
p=Population.decode(Path('model').read_bytes())
x=np.frombuffer(sys.stdin.buffer.read(),'<f8').reshape(-1,480)
y=p.predict(x)[0]
sys.stdout.buffer.write(y.astype('<f4').tobytes())
"""
    with tempfile.TemporaryDirectory() as td:
        folder=Path(td)
        for name in ('population11bn','sensor11bm','expert11bn','crossmodal11bm'):
            shutil.copyfile(Path(pop.__file__).with_name(name+'.py'),folder/(name+'.py'))
        (folder/'model').write_bytes(record)
        r=subprocess.run([sys.executable,'-IB','-c',code],input=test.astype('<f8').tobytes(),
                         cwd=td,capture_output=True,check=True,timeout=30)
        return np.frombuffer(r.stdout,'<f4').reshape(-1,10)


def run(x,bank,eyes,old,seed,admission='legacy',threshold=0.,export=None):
    rng=np.random.default_rng(seed)
    newcomers=rng.permutation(sorted(set(range(6))-set(old))).tolist()
    def group(voices,start,stop):
        block=x[list(voices),:,start:stop]
        labels=np.broadcast_to(np.arange(10)[None,:,None],block.shape[:3])
        return block.reshape(-1,480),labels.ravel()
    train,y=group(old,0,30)
    reserve=rng.permutation(group(old,30,40)[0])[:250]
    teacher=Learner(480,10,seed,80)
    for _ in range(20):
        order=rng.permutation(len(y))
        for start in range(0,len(y),64):
            idx=order[start:start+64]
            teacher.learn(train[idx],y[idx])
    p=pop.Population(unpack(assimilate(teacher.w)))
    del teacher,train,y
    root=p.encode()
    deployed=pop.Population.decode(root) if threshold else p
    sequential=last=p.base
    snapshots=[]
    heads={}
    history=[]
    for i,voice in enumerate(newcomers):
        audio,labels,images=observations(group([voice],0,30),bank,seed*10+i)
        calls=[]
        def ask(j):
            if j in calls or j not in range(len(labels)) or len(calls)>=12:
                raise RuntimeError('invalid teacher request')
            calls.append(j)
            return int(labels[j])
        candidate,asked,votes=p.propose(eyes,audio,images,reserve,ask,admission=admission)
        if tuple(calls)!=asked:
            raise AssertionError('question ledger')
        if votes is not None:
            sequential,_=pop.adapt(sequential,audio,votes,reserve)
        if candidate is not None:
            last=candidate.expert
            key=p.add(candidate)
            if threshold:
                gate=candidate.gate.copy()
                gate[-1]-=threshold
                candidate=pop.Specialist(p.base,last,gate)
                key=deployed.add(candidate)
            heads[voice]=(key,candidate)
        snapshots.append(deployed.encode())
        history.append(dict(voice=voice,asked=len(calls),joined=candidate is not None,
                            vetoed=votes is None,bytes=len(snapshots[-1])))
    p=deployed
    # Construct and shuffle the final exam only after all choices are frozen.
    a,b=group(old,40,50),group(newcomers,30,50)
    order=rng.permutation(900)
    test=np.vstack((a[0],b[0]))[order]
    gold=np.r_[a[1],b[1]][order]
    speaker=np.repeat(old+tuple(newcomers),[100]*3+[200]*3)[order]
    base=p.base.scores(test)
    prior=base.argmax(1)==gold
    votes,choice=p.predict(test)
    selected=np.array(choice,dtype=object)
    oracle=base.copy()
    wrong=0
    for v in newcomers:
        mask=speaker==v
        target=None
        if v in heads:
            target,h=heads[v]
            oracle[mask]=h.expert.scores(test)[mask]
        wrong+=int((selected[mask]!=target).sum())
    for i,row in enumerate(history):
        own=speaker==row['voice']
        after=pop.Population.decode(snapshots[i]).predict(test)[0].argmax(1)==gold
        final=votes.argmax(1)==gold
        row.update(own_after=int(after[own].sum()),own_before=int(prior[own].sum()),
                   own_final=int(final[own].sum()),lost_later=int((own&after&~final).sum()))
    result={}
    for name,scores in [('base',base),('last',last.scores(test)),('sequential',sequential.scores(test)),
                        ('oracle',oracle),('population',votes)]:
        hit=scores.argmax(1)==gold
        result[name]={}
        for label,mask in [('old',order<300),('new',order>=300)]:
            result[name][label]=dict(correct=int((hit&mask).sum()),gained=int((hit&mask&~prior).sum()),
                                     lost=int((~hit&mask&prior).sum()))
    blob=p.encode()
    if not np.array_equal(restart(blob,test),votes):
        raise AssertionError('restart drift')
    # Rebuild in reverse order, then remove every head from the end of the actual history.
    reverse=pop.Population.decode(root)
    for _,h in reversed(list(heads.values())):
        reverse.add(h)
    if reverse.encode()!=blob:
        raise AssertionError('insertion order')
    for i in reversed(range(3)):
        v=newcomers[i]
        if v in heads:
            reverse.forget(heads[v][0])
        earlier=root if not i else snapshots[i-1]
        if reverse.encode()!=earlier:
            raise AssertionError('retraction drift')
    if not np.array_equal(reverse.predict(test)[0],base):
        raise AssertionError('base changed')
    if export is not None:
        with export.open('xb') as f:
            f.write(blob)
    return dict(seed=seed,old=old,history=history,results=result,wrong_new=wrong,
                wrong_old=int((selected[order<300]!=None).sum()),heads=len(heads),
                used=len(set(choice)-{None}),bytes=len(blob),sha256=sha256(blob).hexdigest())


def aggregate(rows):
    if len(rows)!=20 or len({tuple(r['old']) for r in rows})!=20:
        raise ValueError('incomplete partitions')
    total={}
    for arm in rows[0]['results']:
        total[arm]={k:{m:sum(r['results'][arm][k][m] for r in rows)
                       for m in ('correct','gained','lost')} for k in ('old','new')}
    def net(arm):
        return total[arm]['new']['correct']-total['base']['new']['correct']
    multi=sum(r['used']>=2 for r in rows)
    met=(multi>=10 and net('oracle')>0 and 5*net('population')>=4*net('oracle')
         and net('population')>max(net('sequential'),net('last'))
         and 4*total['population']['old']['lost']<=total['sequential']['old']['lost'])
    return dict(passed=met,totals=total,multi=multi,asked=sum(h['asked'] for r in rows for h in r['history']),
                lost_later=sum(h['lost_later'] for r in rows for h in r['history']),
                wrong_new=sum(r['wrong_new'] for r in rows),wrong_old=sum(r['wrong_old'] for r in rows))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--data',type=Path,default=Path('data'))
    parser.add_argument('--model',type=Path,default=Path('tmp/bm/pocket/model.vwp'))
    parser.add_argument('--out',type=Path,default=Path('tmp/bn/population.json'))
    args=parser.parse_args()
    x,bank=material(args.data)
    eyes=Pocket.load(args.model)._sensors['digits']
    rows=[run(x,bank,eyes,old,27180+i) for i,old in enumerate(combinations(range(6),3))]
    report=aggregate(rows)
    print(report)
    with args.out.open('x') as out:
        json.dump(dict(**report,rows=rows),out,separators=(',',':'),allow_nan=False)
        out.write('\n')
