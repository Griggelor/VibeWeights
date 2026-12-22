"""Breakfast: sample fixed clocks without event hints, plus annotated endpoints."""
from collections import defaultdict, Counter
from pathlib import PurePosixPath
import hashlib
import io
import json
import sys
import tarfile
import numpy as np
from breakfast11ai import check, MOVIES, LABELS, annotations, measure
from vibeweights.action11ah import grid, Readout


def effect(action):
    if action.startswith('take_'):
        return 'held'
    if action.startswith(('cut_', 'peel_', 'crack_', 'squeeze_')):
        return 'separated'
    if action.startswith(('fry_', 'stirfry_')):
        return 'heated'
    if action.startswith('stir_'):
        return 'mixed'
    if action.startswith('put_'):
        return 'placed'
    if action.startswith(('add_', 'pour_', 'spoon_', 'butter_', 'smear_')):
        return 'added'
    raise ValueError(action)


def clocks(spans):
    """Fixed-clock forecasts ignore any action already in progress."""
    for kind, times in (('clock',range(150,601,150)), ('end',[b for a,b,_ in spans[:-2] if b>=96])):
        for t in times:
            history = tuple(name for a,b,name in spans if b <= t)
            future = tuple(name for a,b,name in spans if a > t)
            if len(future) >= 2:
                now = effect(history[-1]) if history else 'none'
                yield kind,t,history,(now,effect(future[0]),future[0],future[:2])


def background(images):
    import cv2
    median = np.median(images,axis=0).astype(np.uint8)
    key, desc = cv2.ORB_create(1000,fastThreshold=9).detectAndCompute(median,None)
    return grid(median.astype(float)),np.array([p.pt for p in key]),desc


def similar(a,b):
    import cv2
    if np.corrcoef(a[0],b[0])[0,1] >= .80:
        return True
    if a[2] is None or b[2] is None or len(b[2])<2:
        return False
    pairs = cv2.BFMatcher(cv2.NORM_HAMMING).knnMatch(a[2],b[2],k=2)
    selected = [u for u,v in pairs if u.distance<.74*v.distance]
    if len(selected)<14:
        return False
    _,ok = cv2.findHomography(np.float32([a[1][u.queryIdx] for u in selected]),
                              np.float32([b[1][u.trainIdx] for u in selected]),cv2.RANSAC,4.)
    return ok is not None and ok.sum()>=14


def capture(movies,labels):
    import av
    import cv2
    cv2.setNumThreads(1)
    cv2.setRNGSeed(11)
    check(movies,MOVIES)
    check(labels,LABELS)
    chosen = annotations(labels)
    rows, rooms, hashes = [],defaultdict(list),set()
    with tarfile.open(movies,'r|gz') as z:
        for member in z:
            p = PurePosixPath(member.name)
            if not member.isfile() or p.suffix != '.avi':
                continue
            key = p.parts[-3],p.parts[-2],p.stem
            if key not in chosen:
                continue
            actor = int(key[0][1:])
            cuts = list(clocks(chosen.pop(key)))
            raw = z.extractfile(member).read()
            sig = hashlib.sha256(raw).digest()
            if sig in hashes:
                raise ValueError('duplicate file')
            hashes.add(sig)
            wanted = {j for _,t,_,_ in cuts for j in range(t-95,t+1)}
            frames = {}
            with av.open(io.BytesIO(raw),format='avi',metadata_errors='replace') as stream:
                last = max(wanted,default=1)
                for i,frame in enumerate(stream.decode(video=0),1):
                    if i==1:
                        rooms[actor].append(frame.reformat(width=320,height=240,format='gray').to_ndarray().copy())
                    if i in wanted:
                        frames[i] = frame.reformat(width=64,height=48,format='gray').to_ndarray().copy()
                    if i>=last:
                        break
            for kind,t,h,target in cuts:
                if t not in frames:
                    continue
                clip = np.stack([frames[i] for i in range(t-95,t+1)])
                still = measure(clip,'still')
                # Local motion at start and end plus observed long-range change.
                movie = np.concatenate([measure(clip[:24],'movie'),measure(clip[-24:],'movie'),
                         grid(clip[-12:].mean(0)-clip[:12].mean(0)),measure(clip[::4],'movie')])
                rows.append((actor,kind,h,target,still,movie))
    if chosen or len(rooms)!=52:
        raise ValueError('incomplete source')
    views = {k:background(v) for k,v in rooms.items()}
    duplicates = {a for a in views if a<42 and any(similar(views[a],views[b]) for b in views if b>=42)}
    return [r for r in rows if r[0] not in duplicates],dict(files=len(hashes),excluded=len(duplicates))


def evaluate(rows,kind):
    train = [r for r in rows if r[0]<42 and r[1]==kind]
    test = [r for r in rows if r[0]>=42 and r[1]==kind]
    vocab = sorted({a for r in train for a in r[2]})
    def history(h):
        return np.tile([int(v) for a in vocab for v in (a in h, h[-1:]==(a,),h.count(a))],4)
    def x(data,mode):
        def parts(r):
            if mode=='past':
                return history(r[2])
            if mode=='guided':
                return np.r_[history(r[2]),r[5]]
            return r[4 if mode=='still' else 5]
        return np.stack([parts(r) for r in data])
    labels = [sorted({r[3][j] for r in train}) for j in range(4)]
    y = np.hstack([np.eye(len(v))[[v.index(r[3][j]) for r in train]] for j,v in enumerate(labels)])
    scores = {}
    for mode in ('still','movie','past','guided'):
        output = Readout().fit(x(train,mode),y).scores(x(test,mode))
        parts = np.split(output,np.cumsum(list(map(len,labels)))[:-1],axis=1)
        scores[mode] = np.array([[labels[j][p]==r[3][j] for j,p in enumerate(indices)]
                               for r,indices in zip(test,zip(*(a.argmax(1) for a in parts)))])
    previous, outcomes = defaultdict(set),defaultdict(set)
    for r in test:
        if r[2]:
            previous[r[2][-1]].add(r[3][1])
            outcomes[r[3][1]].add(r[2][-1])
    return dict(train=len(train),test=len(test),people=[len({r[0] for r in group}) for group in (train,test)],
                varying_outcomes=sum(len(s)>1 for s in previous.values()),
                varying_actions=sum(len(s)>1 for s in outcomes.values()),
                hits={k:v.sum(0).tolist() for k,v in scores.items()},
                gains=(scores['movie'] & ~scores['still']).sum(0).tolist(),
                losses=(scores['still'] & ~scores['movie']).sum(0).tolist())


if __name__ == '__main__':
    data,counts = capture(*sys.argv[1:])
    print('PT11AJ BREAKFAST '+json.dumps(dict(capture=counts,clock=evaluate(data,'clock'),
                                                end=evaluate(data,'end')),separators=(',',':')))
