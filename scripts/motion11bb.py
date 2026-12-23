"""Generate query-independent heads from track, speech and a written displacement note."""
import subprocess,struct
import numpy as np
from pathlib import Path
from vibeweights.motion11ay import trajectory,camera
from vibeweights.ear11ay import features
from vibeweights.compiler11bb import channel,trip,numbers
from notes11bb import learn_tags

ROOT=Path(__file__).resolve().parents[1]
PHRASES=[
    ('Start bei {} Metern, danach ostwärts.','Start bei {} Metern, danach westwärts.'),
    ('Von Meter {} geht es ostwärts.','Von Meter {} geht es westwärts.'),
    ('Ab {} m rollt der Wagen ostwärts.','Ab {} m rollt der Wagen westwärts.')]


def decode(file):
    def ff(*args):
        return subprocess.check_output(['ffmpeg','-loglevel','error','-i',str(file),*args,'-'])
    raw=ff('-an','-vf',r"select=between(mod(n\,180)\,18\,48)*not(mod(n\,3)),crop=1152:324:64:161,scale=128:36:flags=area,format=gray",
           '-fps_mode','passthrough','-f','rawvideo')
    video=np.frombuffer(raw,'u1').reshape(9,11,36,128)
    audio=np.frombuffer(ff('-vn','-ar','8000','-ac','1','-f','s16le'),'<i2')
    x=np.stack([features(audio[8000*(i*6+2):8000*(i*6+3)]) for i in range(9)])
    return np.stack([trajectory(f) for f in video]),x


def terms(speed,seconds,direction,initial):
    row=np.array([speed,seconds,direction,initial],float)
    v=np.r_[1.,row]
    return np.r_[v,[row[i]*row[j] for i in range(4) for j in range(i,4)],
                 [row[i]*row[j]*row[k] for i in range(4) for j in range(i,4) for k in range(j,4)]]


def fit_motion():
    rng=np.random.default_rng(10885)
    rows=[]
    goals=[]
    phrases=[]
    directions=[]
    # Only observations at three future times, no target coefficient labels.
    for i in range(600):
        v,t=rng.integers(1,10,2)
        if (v+t)%3==0:
            continue
        d=int(rng.choice([-1,1]))
        start=round(float(rng.uniform(-9,9)),3)
        texts=PHRASES[i%2]
        phrases.append(texts[int(d<0)].format(start))
        directions.append(d)
        rows.append(terms(v,t,d,start))
        goals.append(start+d*v*(t+np.array([0.,1.,2.])))
    transform=np.linalg.pinv(np.c_[np.ones(3),np.arange(3.)])
    coefficients=np.linalg.lstsq(np.stack(rows),np.array(goals)@transform.T,rcond=None)[0]
    return dict(tags=learn_tags(phrases,directions),values=sorted(set(directions)),
                matrix=coefficients.round(10).tolist(),count=len(rows))


def compile_trip(rule,speed,time,text):
    if speed is None or time is None or not text:
        raise ValueError('Unvollständige Beobachtung')
    n=numbers(text)
    if len(n)!=1:
        raise ValueError('Startpunkt fehlt oder mehrdeutig')
    sign=channel(text,rule)
    out=terms(speed,time,sign,n[0])@np.array(rule['matrix'])
    if abs(out).max()>127:
        raise ValueError('Außerhalb des Formates')
    quant=np.rint(out).astype(int).tolist()
    # Physical payload sizes exclude common container/decoder overhead.
    prefix=int(round(1000*(out[0]-quant[0])))
    blob=struct.pack('<bbh',*quant,prefix)
    intercept,slope,residual=struct.unpack('<bbh',blob)
    return dict(float32=dict(w=out.astype('f').tolist()),int8=dict(w=quant),
                fp16=dict(w=out.astype('e').astype(float).tolist()),
                hybrid=dict(w=[intercept,slope],prefix=residual/1000))


def movie(s):
    rule=fit_motion()
    motion,audio=decode(ROOT/'data/Fahrstrecke.mp4')
    speeds=s.eye.scores(motion).argmax(1)+1
    heard_scores=s.ear.scores(audio)
    seconds=heard_scores.argmax(1)
    with np.load(ROOT/'data/speech.npz',allow_pickle=False) as data:
        select=(data['s']==1)&(data['y']>0)
        gate=float(np.quantile(s.ear.scores(data['x'][select]).max(1),.05))
        evaluation=(data['s']==2)&(data['y']>0)
        trial=s.ear.scores(data['x'][evaluation])
        uncertain=trial.max(1)<gate
        missed=trial.argmax(1)!=data['y'][evaluation]
    needs_check=heard_scores.max(1)<gate
    rng=np.random.default_rng(8806)
    initial=np.round(rng.uniform(-9,9,9),3)
    directions=rng.choice([-1,1],9)
    text=[PHRASES[2][int(d<0)].format(a) for a,d in zip(initial,directions)]
    def compile_all(v,t,docs):
        return [compile_trip(rule,i,j,b) for i,j,b in zip(v,t,docs)]
    saved=compile_all(speeds,seconds,text)
    changes=dict(audio=compile_all(speeds,np.roll(seconds,1),text),
                 film=compile_all(np.roll(speeds,1),seconds,text),
                 text=compile_all(speeds,seconds,np.roll(text,1)))
    # Only the scorer opens the movie answer sheet after compilation.
    from study11ba import load
    ref=load(ROOT/'docs/evidence/pt11/studio11ay/movie.json')
    v,t=map(np.asarray,[ref['speed'],ref['time']])
    future=np.array([.125,.75,2.25,4.5])
    truth=initial[:,None]+directions[:,None]*v[:,None]*(t[:,None]+future)
    def score(y):
        err=np.abs(y-truth)
        return dict(ok=int((err<=.001).sum()),mae=float(err.mean()),worst=float(err.max()))
    def predict(items,k):
        return np.array([[trip(spec[k],f) for f in future] for spec in items])
    metrics={key:score(predict(saved,key)) for key in saved[0]}
    metrics['direct']=score(initial[:,None]+directions[:,None]*speeds[:,None]*(seconds[:,None]+future))
    metrics['ideal']=score(predict(compile_all(v,t,text),'hybrid'))
    metrics.update({'swap_'+k:score(predict(items,'hybrid')) for k,items in changes.items()})
    missing=0
    for args in [(None,2,text[0]),(3,None,text[0]),(3,2,None)]:
        try:
            compile_trip(rule,*args)
        except ValueError:
            missing+=1
    # Generalization on crossed unused recordings of the PT11AY held-out speaker.
    with np.load(ROOT/'data/speech.npz',allow_pickle=False) as data:
        ids=(data['s']==2)&(data['y']>0)
        spoken=data['y'][ids]
        guess=s.ear.scores(data['x'][ids]).argmax(1)
    idx,j=np.where((spoken[:,None]+np.arange(1,10))%3==0)
    speed=j+1
    seen=s.eye.scores(camera(rng,speed,novel=True)).argmax(1)+1
    errors=[]
    for target,heard,expected,actual in zip(spoken[idx],guess[idx],speed,seen):
        a=round(float(rng.uniform(-9,9)),3)
        d=int(rng.choice([-1,1]))
        state=compile_trip(rule,actual,heard,PHRASES[2][int(d<0)].format(a))['hybrid']
        extra=float(rng.uniform(0,5))
        errors.append(abs(trip(state,extra)-(a+d*expected*(target+extra))))
    confirmed=np.where(needs_check,t,seconds)
    corrected=predict(saved,'hybrid')+directions[:,None]*speeds[:,None]*(confirmed-seconds)[:,None]
    # Simulated confirmations are a separate upper bound, never stored in the lesson.
    feedback=dict(gate=gate,asked=np.flatnonzero(needs_check).tolist(),if_confirmed=score(corrected),
          unseen=dict(asked=int(uncertain.sum()),n=len(trial),errors=int(missed.sum()),
                      caught=int((uncertain&missed).sum())))
    return dict(feedback=feedback,count=rule['count'],speeds=speeds.tolist(),times=seconds.tolist(),expected_times=t.tolist(),
                texts=text,metrics=metrics,missing=missing,heldout=dict(n=len(errors),ok=int((np.array(errors)<.001).sum()),
                motion=int((seen==speed).sum()),speech=int((guess[idx]==spoken[idx]).sum()))),[s['hybrid'] for s in saved],future,truth


if __name__=='__main__':
    from studio11ay import Studio
    print(movie(Studio(ROOT).model)[0])
