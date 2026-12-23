"""Private new media. Validation and exams are separate from practice."""
import gzip
import hashlib
import io
import json
import zipfile
import numpy as np
from material11al import FILES, COUNTS, images as old_images
from vibeweights.course11ai import pack, require

HASH = 'f42ad7744ecf14151c9fa3a86dfb5b24de9d7cb7ffe956ef5de242983459c77e'
PEOPLE = ((1,2,3,4),(5,6),(7,8))
SOURCE = (2,4,6,10,15,17)
TARGET = (1,3,5,9,12,19)


def pictures(log):
    previous = []
    old_images(previous)
    seen = {v[-1] for v in previous}
    data = []
    for part,n in enumerate(COUNTS):
        split = 't10k' if part == 2 else 'train'
        with gzip.open(split+'-images-idx3.gz') as f:
            pixels = np.frombuffer(f.read(),np.uint8,offset=16).reshape(-1,28,28)
        with gzip.open(split+'-labels-idx1.gz') as f:
            labels = np.frombuffer(f.read(),np.uint8,offset=8)
        out = []
        for k,label in enumerate((0,2,3,4,6,8)):
            count = 0
            for i in np.flatnonzero(labels == label):
                p = pixels[i]
                key = hashlib.sha256(p.tobytes()).hexdigest()
                if key in seen:
                    continue
                seen.add(key)
                log.append(['image',part,k,int(i),key])
                out.append(p.reshape(14,2,14,2).mean((1,3)).ravel())
                count += 1
                if count == n:
                    break
            require(count == n,'missing pictures')
        data.append((pack(out),np.repeat(np.arange(6),n)))
    return data


def vector(signals):
    # Three acceleration and three angular velocity axes, 125 observations.
    v = np.stack(signals)
    spectrum = np.log1p(abs(np.fft.rfft(v, axis=2)))[:,:,:32]
    return pack(np.column_stack([v.mean(2),v.std(2),np.diff(v,axis=2).std(2),
                                 v.min(2),v.max(2),spectrum.reshape(len(v),-1),
                                 v.reshape(len(v),6,5,25).mean(3).reshape(len(v),-1)]))


def motion(archive, channel, classes, log, parts=3):
    output,sources = [],[]
    # Separate windows for each subject and channel, even with simultaneous sensors.
    start = {0:0,1:9,2:27}[channel]
    offset = {0:0,1:20,2:40}[channel]
    for part in range(parts):
        people,n = PEOPLE[part],COUNTS[part]
        require(n%len(people) == 0,'unbalanced subjects')
        signals = []
        for k,activity in enumerate(classes):
            for person in people:
                for t in range(n//len(people)):
                    path = f'data/a{activity:02}/p{person}/s{offset+t+1:02}.txt'
                    signal = np.loadtxt(io.BytesIO(archive.read(path)),delimiter=',',
                                        usecols=range(start,start+6))
                    require(signal.shape == (125,6) and np.isfinite(signal).all(), 'bad sensor')
                    signals.append(signal.T)
                    log.append([channel,part,k,path])
                    if part == 0:
                        sources.append((person,k))
        output.append((vector(signals),np.repeat(np.arange(6),n)))
    return output,sources


def material():
    for path, digest in {**{k:v for k,v in FILES.items() if k.endswith('.gz')},
                         'activities.zip':HASH}.items():
        with open(path,'rb') as f:
            require(hashlib.file_digest(f,'sha256').hexdigest()==digest,'archive drift')
    log = []
    pics = pictures(log)
    with zipfile.ZipFile('activities.zip') as archive:
        arm,sources = motion(archive,1,TARGET,log)
        leg,_ = motion(archive,2,TARGET,log)
    train,cal,test = map(list,zip(pics,arm,leg))
    monitor,lesson = [],[]
    for x,y in cal:
        mask = np.arange(len(y))%12 < 4
        monitor.append((x[mask],y[mask]))
        lesson.append((x[~mask],y[~mask]))
    require(len({r[-1] for r in log})==len(log),'duplicate evidence')
    return train,monitor,lesson,test,sources,hashlib.sha256(json.dumps(log).encode()).hexdigest()


def origin():
    with open('activities.zip','rb') as f:
        require(hashlib.file_digest(f,'sha256').hexdigest()==HASH,'archive drift')
    log = []
    with zipfile.ZipFile('activities.zip') as archive:
        # Six different activities and torso only. No target class, image or exam window.
        data,_ = motion(archive,0,SOURCE,log,parts=2)
    return data,hashlib.sha256(json.dumps(log).encode()).hexdigest()
