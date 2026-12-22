"""MOT16 event-level reacquisition with public proposals. No test-time track updates."""
from collections import defaultdict, Counter
import hashlib
import io
import json
import sys
import zipfile
import numpy as np

SOURCE = 'b944a7ddf0fbce8742a238b9717658d26a8810ab8595e94ba7b0d9ffad3a291b'
MODES = ('motion','appearance','combined')
TAGS = ('hidden','return','plus5','plus15','crowded','similar')


def episodes(track):
    """Teacher-only choice of two prior boxes, a low-visibility and return window."""
    times = sorted(track)
    active = None
    for t in times:
        if track[t][1] <= .1:
            if active is None:
                active = t
            continue
        if active is None:
            continue
        start,active = active,None
        if t-start < 2:
            continue
        before = next((p for p in range(start-1,start-51,-1)
                       if p in track and p-5 in track and min(track[p][1],track[p-5][1]) >= .65),None)
        after = next((p for p in range(t,t+51) if p in track and track[p][1] >= .65),None)
        if before is None or after is None or not all(p in track for p in range(before-5,after+1)):
            continue
        if any(track[p][1] <= .1 for p in range(t,after)):
            continue
        yield before,(start+t-1)//2,after


def iou(boxes, box):
    low = np.maximum(boxes[:,:2],box[:2])
    high = np.minimum(boxes[:,:2]+boxes[:,2:],box[:2]+box[2:])
    area = np.maximum(0.,high-low).prod(1)
    return area/np.maximum(1.,boxes[:,2:].prod(1)+box[2:].prod()-area)


def describe(frame, box):
    import cv2
    x,y,w,h = box
    lo = np.maximum(0, np.rint([x+.18*w,y+.12*h]).astype(int))
    hi = np.maximum(0, np.rint([x+.82*w,y+.94*h]).astype(int))
    crop = frame[lo[1]:hi[1],lo[0]:hi[0]]
    if not crop.size:
        return np.zeros(3*216)
    small = cv2.resize(crop,(16,36),interpolation=cv2.INTER_AREA).astype(np.int32)//43
    idx = small@np.array([36,6,1])
    return np.sqrt(np.concatenate([np.bincount(a.ravel(),minlength=216)
                                   for a in np.split(idx,3)])/idx.size)


def locate(anchor, prior, reference, elapsed, boxes, features):
    if not len(boxes):
        return dict.fromkeys(MODES)
    def center(b):
        return b[...,:2]+.5*b[...,2:]
    anticipated = center(anchor)+(center(anchor)-center(prior))*min(elapsed,30)/5.
    distance = np.linalg.norm(center(boxes)-anticipated,axis=1)/max(10.,anchor[3])
    geometry = np.abs(np.log(boxes[:,3]/anchor[3]))
    motion = np.exp(-distance/(.55+.025*elapsed)-geometry)
    appearance = features@reference
    fused = .7*appearance+.3*motion
    def select(scores,limit):
        best = int(scores.argmax())
        return boxes[best] if scores[best] >= limit else None
    return dict(motion=select(motion,.25), appearance=select(appearance,.62), combined=select(fused,.63))


def score(proposal, truth, others):
    if proposal is None:
        return 'abstain'
    own = iou(proposal[None],truth)[0]
    foreign = iou(others,proposal).max(initial=0)
    if foreign > own and foreign >= .4:
        return 'other'
    return 'hit' if own >= .4 else 'miss'


def sequence(z, root):
    import cv2
    from functools import lru_cache
    tracks, by_time, det = defaultdict(dict),defaultdict(dict),defaultdict(list)
    for row in np.loadtxt(io.BytesIO(z.read(root+'/gt/gt.txt')),delimiter=','):
        if row[6] == 1 and row[7] == 1:
            t,k = map(int,row[:2])
            box = row[2:6]-[1,1,0,0]
            tracks[k][t] = box,row[8]
            by_time[t][k] = box
    for row in np.loadtxt(io.BytesIO(z.read(root+'/det/det.txt')),delimiter=','):
        if row[6] >= -1 and np.all(row[4:6]>0):
            det[int(row[0])].append((row[6],row[2:6]-[1,1,0,0]))
    @lru_cache(maxsize=6)
    def load(t):
        raw = z.read(root+f'/img1/{t:06d}.jpg')
        return cv2.imdecode(np.frombuffer(raw,np.uint8),cv2.IMREAD_COLOR)
    @lru_cache(maxsize=40)
    def candidates(t):
        boxes = np.array([b for _,b in sorted(det[t],key=lambda p:-p[0])[:150]]).reshape(-1,4)
        return boxes,np.array([describe(load(t),b) for b in boxes])
    stats = {tag:{m:Counter() for m in MODES} for tag in TAGS}
    coverage = Counter()
    seen = set()
    for k,track in tracks.items():
        for start,hidden,back in episodes(track):
            if (k,back) in seen:
                continue
            seen.add((k,back))
            anchor,prior = track[start][0],track[start-5][0]
            ref = describe(load(start),anchor)
            for tag,t in zip(TAGS[:4],(hidden,back,back+5,back+15)):
                if t not in track or (tag!='hidden' and track[t][1]<.65):
                    continue
                boxes,f = candidates(t)
                predicted = locate(anchor,prior,ref,t-start,boxes,f)
                # Scoring only. A second person's box is never a proposal source.
                target = track[t][0]
                others = np.array([b for j,b in by_time[t].items() if j!=k]).reshape(-1,4)
                tags = [tag]
                if tag == 'return' and len(others):
                    near = others[np.linalg.norm(others[:,:2]-target[:2],axis=1)<2*target[3]]
                    if len(near):
                        tags.append('crowded')
                        if max(describe(load(t),b)@ref for b in near)>=.62:
                            tags.append('similar')
                for group in tags:
                    coverage[group] += int(iou(boxes,target).max(initial=0)>=.4)
                    for m,box in predicted.items():
                        stats[group][m][score(box,target,others)] += 1
    return dict(scene=root.split('/')[-1], events=len(seen), tracks=len({k for k,_ in seen}),
                coverage=coverage, stats=stats)


if __name__ == '__main__':
    import cv2
    cv2.setNumThreads(1)
    with open(sys.argv[1],'rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest() != SOURCE:
            raise ValueError('unexpected MOT16 archive')
    with zipfile.ZipFile(sys.argv[1]) as z:
        roots = sorted(n[:-10] for n in z.namelist() if n.startswith('train/') and n.endswith('/gt/gt.txt'))
        if len(roots) != 7:
            raise ValueError('unexpected MOT16 split')
        for root in roots:
            print('PT11AJ TRACK '+json.dumps(sequence(z,root),separators=(',',':')),flush=True)
