"""Independent D5/D6 scalar audit from freshly reconstructed PT11A states.

Run with PYTHONPATH=src python tests/replay_transfer11d.py. The independent
story simulation checks physical outcomes and does not parse the text again.
"""
from collections import Counter, defaultdict
from hashlib import sha256
import itertools
import json
import math
from pathlib import Path
import random
import sys
import tempfile

from test_audit11c import readout
from test_exchange_audit11d import learn, infer, label
from replay11d import starting_pair, digest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
try:
    from preschool_course11 import freeze
finally:
    sys.path.pop(0)


def rng(*keys):
    s=':'.join(map(str,keys))
    return random.Random(int(sha256(s.encode()).hexdigest(),16))
def x(r):
    return tuple(r.uniform(-1,1) for _ in range(3))+(1.,)
def old(seed,subject,split,size):
    r=rng('data',subject,split,seed)
    by_label=[[],[]]
    while min(map(len,by_label))<size//2:
        v=x(r)
        s,t,u,_=v
        y=int({'old_a':20*s+12*t-7*u+2,'old_b':-4*s+10*t+6*u-1,
               'new':-20*s+8*t+16*u-1,'omitted':10*s-16*t+20*u+1}[subject]>0)
        if len(by_label[y])<size//2: by_label[y].append((v,bool(y)))
    result=by_label[0]+by_label[1]
    r.shuffle(result)
    return result
def later(base,seed,blocked,version):
    core=base['shared']
    heads=base['heads'].copy()
    for n in range(96):
        s=('old_a','old_b')[n%2]
        head=heads[s]
        for x,y in old(seed,s,f'{version}-{n}',8):
            assert x not in blocked
            blocked.add(x)
            h,p=readout(core,head,x)
            d=.08*(y-p)
            g=[.1*d*w*(1-t)*(1+t) for w,t in zip(head[:4],h[:4])]
            core=[[w+a*v for w,v in zip(row,x)] for row,a in zip(core,g)]
            head=[w+d*t for w,t in zip(head,h)]
        heads[s]=head
    return dict(shared=core,heads=heads)

def audit(folder,revision):
    if not __debug__:
        raise RuntimeError("Run without -O so all assertions are enabled")
    def report(name):
        return json.loads((ROOT/"docs/evidence/pt11"/(name+"11d.json")).read_text(encoding="utf-8"))
    stories=defaultdict(Counter)
    data=report("revision" if revision else "partial")
    assert data["parent"]==digest(report("partial" if revision else "joint"))
    modes=["free","repeat","joint","to_a","to_b"]+(["direct"] if revision else [])
    start=741 if revision else 721
    count=2 if revision else 4
    version="pt11d6-v1" if revision else "pt11d5-v1"
    roles='ab'
    phases=['after','fresh']
    C=Counter()
    for seed in range(start,start+16):
        states,_,inv=freeze(folder,seed)
        base=states["spaced96"]
        core=base['shared']
        for world in ('near','far'):
            group=data['worlds'][world]
            row=(group['rows'] if revision else group)[seed-start]
            assert row['seed']==seed
            print(seed,world,end=' ',flush=True)
            blocked=set(map(tuple,inv))
            def reserve(rows):
                assert not blocked.intersection(rows) and len(rows)==len(set(rows))
                blocked.update(rows)
            origin=starting_pair(base,seed)
            r=rng('pt11d5-v1','probe',seed)
            match=[]
            samples=[]
            for axis in range(3):
                offset=r.uniform(0.,2*math.pi)
                plane=[]
                for j in range(8):
                    t=offset+j*math.pi/8
                    sign=(-1)**j if revision else 1
                    coords=[sign*math.cos(t),sign*math.sin(t),1.]
                    coords.insert(axis,0.)
                    plane.append(tuple(coords))
                reserve(plane)
                samples.append(plane)
                classes=[]
                for o in roles:
                    targets=[label(o,world,v) for v in plane]
                    classes.append(sum(int(t)<<k for k,t in enumerate(targets)))
                if classes[0] not in (0,255) and classes[0]^classes[1] in (0,255):
                    match.append([axis,classes[0]!=classes[1]])
            relation=match[0] if len(match)==1 else None
            assert relation==row["relation"]
            if relation:
                assert relation==[2,world=="far"]
                if not revision:
                    center=[a+b for a,b in zip(samples[2][0][:3],samples[2][1][:3])]
                    direction=[v/math.hypot(*center) for v in center]
                    def affected(v):
                        return v[2]==0 and sum(a*b for a,b in zip(v,direction))>math.cos(math.pi/32)
                    point=direction+[1]
                    assert not any(affected(v) for group in samples for v in group)
                    assert affected(point) and label("b",world,point)==(label("a",world,point)^relation[1])
                    assert row["counterexample"] is True
            else:
                assert not revision and seed==729 and row["counterexample"] is None
            def calibrate(own, from_axis, to_axis,withdraw=False):
                heads=own.copy()
                for idx in range(from_axis,to_axis):
                    for o in roles:
                        points=samples[idx][int(withdraw and o=='a' and idx==2):]
                        heads[o]=learn(core,heads[o],[(v,label(o,world,v)) for v in points])
                return heads
            ckpt=json.loads(json.dumps(calibrate(origin,0,2)))
            normal=calibrate(origin,0,3)
            revoked=calibrate(origin,0,3,True)
            assert normal==calibrate(ckpt,2,3) and revoked==calibrate(ckpt,2,3,True)
            assert normal['b']==revoked['b'] and normal['a']!=revoked['a']
            def choose(head,points,n):
                margins=[abs(.5-infer(core,head,v)[1]) for v in points]
                idx=sorted(sorted(range(len(points)),key=margins.__getitem__)[:n])
                return [points[i] for i in idx]
            if revision:
                direct=origin.copy()
                r=rng('pt11d6-v1','direct',seed)
                for _ in range(3):
                    for o in roles:
                        raw=[x(r) for i in range(32)]
                        reserve(raw)
                        direct[o]=learn(core,direct[o],[(v,label(o,world,v)) for v in choose(direct[o],raw,8)])
            menus=[]
            r=rng('pt11d5-v1','offer',seed)
            for n in range(21):
                menu={}
                for o in roles:
                    raw=[x(r) for i in range(32)]
                    reserve(raw)
                    plane=[(a,b,0.,1.) for a,b,c,_ in raw[:4*count]] if relation else []
                    reserve(plane)
                    menu[o]=(raw,plane)
                menus.append(menu)
            future=later(base,seed,blocked,version+('-later' if revision else '-old'))['shared']
            sets={}
            for phase in phases:
                r=rng(version,'exam',seed,phase)
                sets[phase]=[x(r) for j in range(512)]
                reserve(sets[phase])
            trajectories={}
            outcomes={}
            def train(own,mode):
                heads=own.copy()
                transcripts=[]
                sent=[]
                free=relation is None or mode in ['free','direct','withdrawn']
                for menu in menus:
                    selected={o:choose(heads[o],raw,8) if free else choose(heads[o],plane,count)+choose(heads[o],raw[4*count:],8-count)
                              for o,(raw,plane) in menu.items()}
                    transcripts.append(selected)
                    for o,peer in zip(roles,roles[::-1]):
                        batch=[]
                        for index,v in enumerate(selected[o]):
                            batch.append((v,label(o,world,v)))
                            if index<count:
                                if not free and mode in ('joint','to_'+o):
                                    offer=selected[peer][index]
                                    target=label(peer,world,offer)^relation[1]
                                    assert offer[2]==0.
                                    batch.append((offer,target))
                                    sent.append((o,offer,target))
                                else:
                                    batch.append(batch[-1])
                        assert len(batch)==8+count
                        heads[o]=learn(core,heads[o],batch)
                return heads,transcripts,sent
            runs={mode:train(direct if mode=='direct' else normal,mode) for mode in modes}
            if revision:
                runs['withdrawn']=train(revoked,'withdrawn')
                assert row['exact_replay'] and runs['withdrawn']==train(calibrate(ckpt,2,3,True),'withdrawn') and not runs['withdrawn'][2]
                assert runs['joint']==train(calibrate(ckpt,2,3),'joint')
                assert runs['free'][0]['b']==runs['withdrawn'][0]['b']
                runs['stale']=({'a':runs['withdrawn'][0]['a'],'b':runs['joint'][0]['b']},[],[])
            for mode,(heads,transcripts,sent) in runs.items():
                if mode in modes:
                    assert digest(transcripts)==row['selections'][mode],(seed,world,mode)
                    C['selections']+=1
                    wrong=sum(label(o,world,v)!=target for o,v,target in sent)
                    assert [len(sent),wrong]==row['audit'][mode]
                    C['sent_'+mode]+=len(sent)
                    C['wrong']+=wrong
                trajectories[mode]=heads
                outcomes[mode]={}
                for phase,points in sets.items():
                    if phase=='fresh' and mode not in modes: continue
                    current=core if phase=='after' else future
                    hits={o:{i for i,v in enumerate(points) if
                        (infer(current,heads[o],v)[1]>=.5)==label(o,world,v)} for o in roles}
                    summary=[len(hits['a']),len(hits['b']),len(hits['a'] & hits['b'])]
                    outcomes[mode][phase]=hits
                    C['score_triples']+=1
                    C['single']+=len(points)*2
                    C[(world,mode,phase)]+=summary[-1]
                    assert summary==row['scores'][phase][mode],(seed,world,mode,phase,summary)
            for o,peer in zip(roles,roles[::-1]):
                one_way='to_'+peer
                assert trajectories['repeat'][o]==trajectories[one_way][o]
                for phase in phases:
                    assert outcomes['repeat'][phase][o]==outcomes[one_way][phase][o]
            if not revision:
                continue
            removed=outcomes['withdrawn']['after']
            stale=outcomes['stale']['after']
            assert stale['a']==removed['a'] and stale['b']==outcomes['joint']['after']['b']
            assert len(stale['b']^removed['b'])==row['stale_changes']
            C[world+'_stale']+=row['stale_changes']
            C[world+'_lost_stale']+=len(removed['b']-stale['b'])
            C[world+'_gained_stale']+=len(stale['b']-removed['b'])
            for o in roles:
                C[world+'_changes_'+o]+=len(removed[o]^outcomes['joint']['after'][o])
            # Generate the physical trajectories independent of the textual reader.
            r=rng('pt11c-stories-v1',f'pt11d-dual-pt11d6-v1-{seed}')
            for k in range(64):
                signals=[x(r) for _ in range(3)]
                reserve(signals)
                actors=('aab','bba','aba','bab','baa','abb')[k%6]
                r.shuffle(list(range(4)))
                counts=[r.randint(7,11) for _ in range(3)]
                r.shuffle(list(range(3)))
                subj=(0 if k%2==0 else r.choice([1,2]))
                other,spare=r.sample([i for i in range(3) if i!=subj],2)
                events=[(other,subj,None),(subj,spare,0),(spare,other,None),(other,subj,1),(subj,other,None),(spare,subj,2),(other,spare,None)]
                verbs=[r.randrange(3) for _ in range(7)]
                table={}
                for words in itertools.permutations(('plus','minus','transfer')):
                    for switches in itertools.product((False,True),repeat=3):
                        totals_now=counts.copy()
                        for (left,right,slot),v in zip(events,verbs):
                            if slot is not None and not switches[slot]:continue
                            totals_now[left]+=1 if words[v]=='plus' else -1
                            totals_now[right]+=int(words[v]=='transfer')
                        table[words,switches]=totals_now[subj],totals_now[subj]>totals_now[other]
                correct=tuple(label(o,world,v) for o,v in zip(actors,signals))
                for arm in ('joint','repeat','free'):
                    prob=[infer(core,trajectories[arm][o],v)[1] for o,v in zip(actors,signals)]
                    hard=tuple(p>=.5 for p in prob)
                    maybe=tuple(a if not .30<p<.70 else None for a,p in zip(hard,prob))
                    for kind,gates in [('hard',hard),('selective',maybe),('withdrawn',maybe),('oracle',correct),('withdrawn_oracle',correct)]:
                        subsets=[t for t in itertools.product((False,True),repeat=3) if all(g is None or t[j]==g for j,g in enumerate(gates))]
                        for words in itertools.permutations(('plus','minus','transfer')):
                            target=table[words,correct]
                            possible=[words]
                            if kind.startswith('withdrawn'):possible.append((words[0],words[2],words[1]))
                            answers=[table[w,t] for w in possible for t in subsets]
                            score=stories[world,arm,kind]
                            for part,j in (('quantity',0),('more',1)):
                                opts={ans[j] for ans in answers}
                                mark='abstain' if len(opts)>1 else 'correct' if target[j] in opts else 'wrong'
                                score[mark]+=1
                                score[part+'_'+mark]+=1
            print('ok')
    for world,group in data['worlds'].items():
        rows=group['rows'] if revision else group
        for other in modes:
            print(world,other,C[(world,other,'after')],C[(world,other,'fresh')])
            if other=='joint': continue
            def diffs(phase):
                return [r['scores'][phase]['joint'][2]-r['scores'][phase][other][2] for r in rows]
            d=diffs('after')
            assert data['decision']['comparisons'][world][other]==dict(delta=sum(d),wins=sum(v>0 for v in d),ties=d.count(0),fresh_delta=sum(diffs('fresh')))
    print({k:v for k,v in C.items() if not isinstance(k,tuple)})

    for (world,arm,kind),score in stories.items():
        expected=data['worlds'][world]['stories'][arm][kind]
        for metric,value in score.items():
            assert value==expected[metric],(world,arm,kind,metric,value,expected[metric])
        assert score['correct']+score['wrong']+score['abstain']==12288
    if revision:
        assert len(stories)==30
        print('story panels confirmed',len(stories))

if __name__=="__main__":
    with tempfile.TemporaryDirectory() as tmp:
        for revised in (False,True):
            audit(Path(tmp),revised)
