"""Private new observations. Preserve the foundation and unlock new episodes over time."""
import gzip
import io
import hashlib
import zipfile
import numpy as np
from material11an import (material,old_images,am_pictures,IMAGE_CLASSES,ACTIVITIES,COLUMNS,
                          SEGMENTS,vector,pack,require)
from vibeweights.autonomy11an import digest


def additional(first,second):
    prior = []
    old_images(prior)
    am_pictures(prior)
    seen = {v[-1] for v in prior}
    for data in (first,second):
        seen.update(data[4]['image_sha256'])
    log = []
    result = []
    for split,n,people in [('train',48,range(1,5)),('t10k',24,(7,8))]:
        with gzip.open(split+'-images-idx3.gz') as f:
            pixels = np.frombuffer(f.read(),np.uint8,offset=16).reshape(-1,28,28)
        with gzip.open(split+'-labels-idx1.gz') as f:
            labels = np.frombuffer(f.read(),np.uint8,offset=8)
        pics = []
        for label in IMAGE_CLASSES[0]:
            count = 0
            for i in np.flatnonzero(labels==label):
                p = pixels[i]
                key = hashlib.sha256(p.tobytes()).hexdigest()
                if key in seen:
                    continue
                seen.add(key)
                log.append(key)
                pics.append(p.reshape(14,2,14,2).mean((1,3)).ravel())
                count += 1
                if count==n:
                    break
            require(count==n,'missing photos')
        y = np.repeat(np.arange(6),n)
        channels = [(pack(pics),y)]
        with zipfile.ZipFile('activities.zip') as archive:
            for start,offset in zip(COLUMNS[0],(25,41)):
                signals = []
                for a in ACTIVITIES[0]:
                    for person in people:
                        for t in range(offset,offset+12):
                            require(all(t not in used for used in SEGMENTS[0]),'repeated AN segment')
                            path = f'data/a{a:02}/p{person}/s{t:02}.txt'
                            signal = np.loadtxt(io.BytesIO(archive.read(path)),delimiter=',',
                                                usecols=range(start,start+6))
                            require(signal.shape==(125,6) and np.isfinite(signal).all(),'bad motion')
                            signals.append(signal.T)
                            log.append(path)
                channels.append((vector(signals),y.copy()))
        result.append(channels)
    require(len(log)==len(set(log))==1296,'duplicate episode')
    train = []
    for c,((x,y),(xx,yy)) in enumerate(zip(first[0],result[0])):
        order = np.random.default_rng(41100+c).permutation(len(yy))
        train.append((np.vstack([x[:96],xx[order]]),np.r_[y[:96],yy[order]]))
    return train,first[1],first[2],result[1],dict(new=digest(log),base=first[4]['digest'],
                                               target=second[4]['digest'])


def datasets():
    first,second = material(0),material(1)
    return additional(first,second),second
