"""One identity point per object on DAVIS 2017 val. Later masks are scorer-only."""
from collections import Counter
import hashlib
import io
import json
import sys
import zipfile
import numpy as np

SOURCE = 'e3d0b5b77c3d031b000a19e0e25e3e2cac65d183755601bc2cf066df1a2aa492'


def central(points):
    if not len(points):
        return None
    d = points - np.median(points, axis=0)
    return points[(d*d).sum(axis=1).argmin()].copy()


def guess(mask, identity, point):
    if point is None:
        return 'abstain'
    x, y = np.rint(point).astype(int)
    if not (0 <= x < mask.shape[1] and 0 <= y < mask.shape[0]):
        return 'outside'
    hit = int(mask[y,x])
    if hit == identity:
        return 'correct'
    return {0:'background', 255:'void'}.get(hit, 'other')


def distinct_matches(source, target, positions):
    import cv2
    if source is None or target is None or len(target) < 2:
        return np.empty((0,2), np.float32)
    pairs = cv2.BFMatcher(cv2.NORM_HAMMING).knnMatch(source, target, k=2)
    ids = sorted({a.trainIdx for a,b in pairs if a.distance < .72*b.distance and a.distance <= 50})
    return positions[ids]


def flow(a, b, points):
    import cv2
    if not len(points):
        return points
    opts = dict(winSize=(21,21), maxLevel=3)
    p, ok, err = cv2.calcOpticalFlowPyrLK(a, b, points, None, **opts)
    back, reverse, _ = cv2.calcOpticalFlowPyrLK(b, a, p, None, **opts)
    good = ((ok[:,0] > 0) & (reverse[:,0] > 0) & (err[:,0] < 24)
            & (np.linalg.norm(back-points, axis=1) < 1.5)
            & (p >= 0).all(1) & (p < np.array(b.shape[::-1])-.5).all(1))
    return p[good]


class Object:
    def __init__(self, grey, mask, features):
        import cv2
        k, descriptors = features
        corners = cv2.goodFeaturesToTrack(grey, 100, .005, 5, mask=mask.astype(np.uint8))
        pixels = np.column_stack(np.where(mask)[::-1]).astype(np.float32)
        self.start = central(pixels)
        self.points = corners.reshape(-1,2) if corners is not None else pixels[::max(1,len(pixels)//50)]
        self.anchor = descriptors[mask[tuple(np.rint(k).astype(int).T[::-1])]] if descriptors is not None else None
        self.last = self.start
        self.velocity = np.zeros(2)

    def advance(self, a, b, features):
        # The velocity prediction is fixed before looking at the current image.
        early = self.last+self.velocity
        tracked = flow(a, b, self.points)
        if len(tracked) < 6:
            points, desc = features()
            matched = distinct_matches(self.anchor, desc, points)
            if len(matched) >= 4:
                tracked = matched
        self.points = tracked
        prediction = central(tracked) if len(tracked) >= 4 else None
        if prediction is not None:
            self.velocity = prediction-self.last
            self.last = prediction
        else:
            self.velocity = np.zeros(2)
        return dict(track=prediction, static=self.start, velocity=early)


def features(frame):
    import cv2
    k, desc = cv2.ORB_create(1800).detectAndCompute(frame, None)
    return np.asarray([p.pt for p in k], np.float32).reshape(-1,2), desc


def sequence(z, scene):
    from PIL import Image
    from functools import lru_cache
    root = 'DAVIS/JPEGImages/480p/'+scene+'/'
    names = sorted(n for n in z.namelist() if n.startswith(root) and n.endswith('.jpg'))
    def load(name, label=False):
        if label:
            name = name.replace('JPEGImages','Annotations').replace('.jpg','.png')
        with Image.open(io.BytesIO(z.read(name))) as im:
            return np.array(im if label else im.convert('L'))
    previous, first = load(names[0]), load(names[0], True)
    ids = sorted(set(map(int, np.unique(first)))-{0,255})
    initial = features(previous)
    objects = {i:Object(previous,first == i,initial) for i in ids}
    hidden = set()
    missed = set()
    scores = {k:{mode:Counter() for mode in ('track','static','velocity')}
              for k in ('visible','absent','return','small','competition','alone')}
    for name in names[1:]:
        frame = load(name)
        current = lru_cache(maxsize=1)(lambda:features(frame))
        proposals = {i:o.advance(previous, frame, current) for i,o in objects.items()}
        previous = frame
        truth = load(name, True)
        visible = set(map(int,np.unique(truth)))-{0,255}
        missed.update(visible-set(ids))
        for i, guesses in proposals.items():
            if i in visible:
                tags = ['visible', 'competition' if len(visible)>1 else 'alone']
                if i in hidden:
                    tags.append('return')
                if 2*np.count_nonzero(truth == i) < np.count_nonzero(first == i):
                    tags.append('small')
                hidden.discard(i)
            else:
                tags = ['absent']
                hidden.add(i)
            for mode, point in guesses.items():
                result = guess(truth, i, point)
                for tag in tags:
                    scores[tag][mode][result] += 1
    return dict(frames=len(names), objects=len(ids), late=len(missed), scores=scores)


def run(archive):
    import cv2
    cv2.setNumThreads(1)
    cv2.setRNGSeed(11)
    with open(archive,'rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest() != SOURCE:
            raise ValueError('invalid DAVIS archive')
    with zipfile.ZipFile(archive) as z:
        scenes = z.read('DAVIS/ImageSets/2017/val.txt').decode().split()
        if len(set(scenes)) != 30 or len(scenes) != 30:
            raise ValueError('wrong split')
        for scene in scenes:
            result = sequence(z, scene)
            print('PT11AI TRACK '+json.dumps(dict(scene=scene, **result),separators=(',',':')), flush=True)


if __name__ == '__main__':
    run(sys.argv[1])
