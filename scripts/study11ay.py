"""Fixed protocol for four autonomous lines and their cyclic controls."""
import argparse,json
from pathlib import Path
import numpy as np
from vibeweights.life11ay import Materials,Life,LESSONS,CUE,formula,good
from vibeweights.motion11ay import camera
from vibeweights.campus11au import read,write,seal
from material11ax import SEEDS,HERE as AX,corpus,OPS,combinations,require
from paper11aw import TASKS
from dialog11aw import QUERIES
HERE=AX.parent/'studio11ay'
STAGES=(0,512,2048,8192)
NOVEL=[
 ('Wie weit fährt der Wagen bei konstantem Tempo in der genannten Fahrzeit?', 'Bestimme den zurückgelegten Weg bei gleichförmiger Fahrt'),
 ('Welchen Abstand gewinnt die schnellere Bahn in derselben Zeit?', 'Wie weit ist das schnellere Fahrzeug nach dieser Zeit voraus?'),
 ('Welche Entfernung hat der Wagen mit der längeren Fahrtstrecke erreicht?', 'Wie lang ist der weitere der beiden Wege?'),
 ('Wie weit liegen die Endpunkte beider Fahrten auseinander?', 'Bilde die Differenz der zwei Weglängen als positiven Abstand'),
 ('Wie lange dauern beide Fahrten insgesamt?', 'Addiere die beiden Fahrzeiten'),
 ('Wie lang sind die zwei hintereinander gefahrenen Abschnitte zusammen?', 'Gesamtlänge zweier Teilstrecken aus jeweiligem Tempo und Dauer'),
 ('Was ist die kürzere Strecke der beiden Wagen?', 'Wie lang ist der kürzeste der beiden Wege?'),
 ('Zur bisherigen Strecke kommt eine Weiterfahrt mit festem Tempo hinzu', 'Wie weit sind wir nach der Fahrtpause und der zweiten Etappe gekommen?')]


class Test:
    def __init__(self,root):
        self.rng=np.random.default_rng(9072)
        with np.load(root/'speech.npz',allow_pickle=False) as d:
            self.samples=[(d['x'][d['s']==i],d['y'][d['s']==i]) for i in [1,2]]
        self.trips=[]
        for x,y in self.samples:
            idx=np.repeat(np.flatnonzero(y>0),9)
            speed=np.tile(np.arange(1,10),len(idx)//9)
            self.trips.append((idx,speed,camera(self.rng,speed,True)))
        with np.load(root/'digits.npz',allow_pickle=False) as d:
            self.ink=d['t10kx'].reshape(-1,196)/255.
            self.labels=d['t10ky']
        self.x=combinations()[1]
        self.prompts={'old':{t:f for k,_,e,f in TASKS for t in e},
                      'ax':{},
                      'dialog':{q:TASKS[i//2][3] for i,q in enumerate(QUERIES)},
                      'new':{t:f for terms,f in zip(NOVEL,LESSONS.values(),strict=True) for t in terms},
                      'named':LESSONS}
        self.prompts['ax']={t:OPS[k] for t,k in {**corpus('a'),**corpus('b')}.items()}

    def language(self,s,legacy=False):
        result={}
        tests={k:f for d in self.prompts.values() for k,f in d.items()}
        routes=s.routes(tests,legacy)
        scores={}
        for (t,f),(op,_,_,_) in zip(tests.items(),routes):
            scores[t]=int(good(formula(s.work.w,op,self.x),f(*self.x.T)).sum())
        for key,d in self.prompts.items():
            hits=[scores[k] for k in d]
            result[key]=[len(d),hits.count(len(self.x)),sum(hits)]
        return result

    def evaluate(self,s):
        result={}
        for label,(x,y),(idx,v,img) in zip(['familiar','unseen'],self.samples,self.trips):
            audio=s.ear.scores(x).argmax(1)
            motion=s.eye.scores(img).argmax(1)+1
            heard=audio[idx]
            duration=y[idx]
            # Every duration is crossed with each speed. Rotate across durations,
            # preserving speed. Rotate speeds within each recording.
            wrong_time=np.roll(heard,9*(len(idx)//81))
            wrong_speed=np.roll(motion.reshape(-1,9),1,axis=1).ravel()
            target=duration*v
            def score(speed,t):
                return int(good(s.distance(speed,t),target).sum())
            # Missing speech uses the modal training prediction. A repeated frame has zero displacement.
            silent=np.full_like(v,np.bincount(s.ear.scores(s.data.audio).argmax(1)).argmax())
            still=np.full_like(v,int(s.eye.scores(np.zeros((1,img.shape[1]))).argmax())+1)
            result[label]=dict(n_audio=len(y),audio=int((audio==y).sum()),n=len(v),
             motion=int((motion==v).sum()),joint=score(motion,heard),ideal=score(v,duration),
             swap_audio=score(motion,wrong_time),swap_motion=score(wrong_speed,heard),
             no_audio=score(motion,silent),one_frame=score(still,heard),
             exact_audio=score(motion,duration),exact_motion=score(v,heard),
             audio_confusion=np.bincount(y*10+audio,minlength=100).reshape(10,10).tolist())
        result['language']=self.language(s)
        result['digits']=int((s.work.hand.read(self.ink)==self.labels).sum())
        return result


def start(data,parents,i,mode):
    seed=SEEDS[i]
    r=json.loads((AX/'work'/f'{seed}-free-work-4096.json').read_text())
    return Life.begin(data,parents/r['file'],r['token'],seed,mode)


def run(root,parents,out,i,mode):
    data=Materials(root)
    test=Test(root)
    s=start(data,parents,i,mode)
    out.mkdir(exist_ok=True,parents=True)
    records=[]
    for end in STAGES:
        while s.plan.t<end:
            s.step()
        path=out/f'{s.seed}-{mode}-{end}.npz'
        token=write(path,*s.export())
        score=test.evaluate(s)
        require(seal(*s.export())==token,'test mutated learner')
        other=Life.restore(data,*read(path,token))
        require(seal(*other.export())==token,'reload drift')
        z=Life.restore(data,*read(path,token))
        for _ in range(32):
            z.step()
            other.step()
        after=seal(*other.export())
        require(seal(*z.export())==after,'restart drift')
        records.append(dict(step=end,token=token,next=after,file=path.name,score=score,
          visits={k:v[0] for k,v in s.plan.stats.items()},size=len(s.work.known),
          review=dict(s.costs),work=s.work.count.tolist(),discoveries=list(s.log)))
        print(s.seed,mode,end,score['unseen']['joint'],flush=True)
    report=dict(seed=s.seed,mode=mode,parent=s.parent,stages=records,protected=test.language(s,True))
    (out/f'{s.seed}-{mode}.json').write_text(json.dumps(report,indent=1,ensure_ascii=False)+'\n')


if __name__=='__main__':
    a=argparse.ArgumentParser()
    for arg in ('root','parents','out'):
        a.add_argument(arg,type=Path)
    a.add_argument('index',type=int,choices=range(4))
    a.add_argument('mode',choices=('free','cycle'))
    p=a.parse_args()
    run(p.root,p.parents,p.out,p.index,p.mode)
