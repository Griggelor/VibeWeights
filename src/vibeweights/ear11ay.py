"""Waveform interface. The classifier never receives a filename or transcription."""
from functools import lru_cache
import wave
import numpy as np


def waveform(source):
    with wave.open(source,'rb') as f:
        sr,channels=f.getframerate(),f.getnchannels()
        if not (4000<=sr<=192000 and 1<=channels<=2 and f.getsampwidth()==2 and
                0<f.getnframes()<=sr*8 and f.getcomptype()=='NONE'):
            raise ValueError('Bitte eine kurze 16-Bit-PCM-WAV-Datei wählen.')
        data=f.readframes(f.getnframes())
        if len(data)!=f.getnframes()*channels*2:
            raise ValueError('Unvollständige Aufnahme.')
    x=np.frombuffer(data,dtype='<i2').reshape(-1,channels).mean(1)
    if sr!=8000:
        if sr>8000:
            cutoff=3700/sr
            h=np.sinc(2*cutoff*np.arange(-48,49))*np.hamming(97)
            x=np.convolve(x,h/h.sum(),mode='same')
        x=np.interp(np.arange(0,len(x)-1,sr/8000),np.arange(len(x)),x)
    return x


@lru_cache(maxsize=1)
def filters():
    points=700*np.expm1(np.linspace(np.log1p(60/700),np.log1p(3900/700),32))
    f=np.fft.rfftfreq(256,1/8000)[:,None]
    left=(f-points[:-2])/(points[1:-1]-points[:-2])
    right=(points[2:]-f)/(points[2:]-points[1:-1])
    return np.maximum(0,np.minimum(left,right))


def features(samples):
    x=np.asarray(samples,dtype=float)
    if x.ndim!=1 or not 320<=len(x)<=64000 or not np.isfinite(x).all():
        raise ValueError('Bitte eine einzelne Ziffer aufnehmen.')
    x=x-x.mean()
    amp=np.max(abs(x))
    if amp<1.e-6:
        raise ValueError('Kein Sprachsignal erkannt.')
    x=x/amp
    envelope=np.convolve(abs(x),np.ones(100)/100,mode='same')
    active=np.flatnonzero(envelope>envelope.max()*.055)
    x=x[max(0,active[0]-260):active[-1]+260]
    frames=np.lib.stride_tricks.sliding_window_view(np.pad(x,(100,100)),200)[::64]
    power=abs(np.fft.rfft(frames*np.hanning(200),n=256))**2
    bands=power@filters()
    v=np.log(1.e-6+bands/(1.e-10+bands.max()))
    v-=(v.mean(1,keepdims=True)*.7+v.mean(0,keepdims=True)*.3)
    t=np.linspace(0,1,len(v))
    kernels=np.exp(-.5*((t[None,:]-np.linspace(.025,.975,14)[:,None])/.055)**2)
    compressed=kernels@v/kernels.sum(1,keepdims=True)
    return np.r_[compressed.ravel(),v.mean(0),v.std(0)]/4


def unit(x):
    return x/np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1.e-10)


def recall(s,x):
    """Use a personal example only when it is closer than all earlier training samples."""
    scores=s.ear.scores(x)
    guesses=scores.argmax(1)
    used=np.zeros(len(x),bool)
    memory=s.contests.get('voice',[])
    if memory:
        if not hasattr(s.data,'reference'):
            s.data.reference=unit(s.data.audio)
        ref=s.data.reference
        examples=unit(np.array([a for a,y in memory]))
        labels=np.array([y for a,y in memory])
        for j in range(0,len(x),128):
            rows=unit(x[j:j+128])
            similarity=rows@examples.T
            selected=similarity.argmax(1)
            mask=similarity.max(1)>(rows@ref.T).max(1)
            used[j:j+len(rows)]=mask
            guesses[j+np.flatnonzero(mask)]=labels[selected[mask]]
    return guesses,used,scores


def remember(s,x,digit):
    if not 0<=digit<=9:
        raise ValueError('Ungültige Ziffer')
    learned=s.contests.setdefault('voice',[])
    learned[:]=[(a,b) for a,b in learned if a!=x.tolist()]
    learned.append([x.tolist(),digit])
