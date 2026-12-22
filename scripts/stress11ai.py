"""Paired interventions on real frames, supplemental to the natural DAVIS exam."""
from functools import lru_cache
import hashlib
import io
import json
import sys
import zipfile
import numpy as np
from track11ai import Object, features, guess, SOURCE


def transform(x, mode, index, label=False):
    import cv2
    if index < 9 or mode == 'natural':
        return x
    if mode == 'shutter':
        return np.full_like(x, 0 if label else 128) if index < 14 else x
    h,w = np.array(x.shape)-1
    src = np.float32([[0,0],[w,0],[w,h],[0,h]])
    dst = np.float32([[.13*w,.12*h],[w,0],[w,h],[.13*w,.88*h]])
    return cv2.warpPerspective(x, cv2.getPerspectiveTransform(src,dst), (w+1,h+1),
                               flags=cv2.INTER_NEAREST if label else cv2.INTER_LINEAR)


def probe(z, scene):
    from PIL import Image
    def load(t, label=False):
        folder, ext = ('Annotations','png') if label else ('JPEGImages','jpg')
        name = f'DAVIS/{folder}/480p/{scene}/{t:05d}.{ext}'
        with Image.open(io.BytesIO(z.read(name))) as im:
            return np.array(im if label else im.convert('L'))
    previous, first = load(0), load(0,True)
    ids = sorted(set(map(int,np.unique(first)))-{0,255})
    initial = features(previous)
    modes = ('natural','tilt','shutter')
    objects = {m:{k:Object(previous,first==k,initial) for k in ids} for m in modes}
    last = {m:previous for m in modes}
    stats = {m:np.zeros((3,4),int) for m in modes}
    for t in range(1,20):
        x = load(t)
        predictions = {}
        for m in modes:
            frame = transform(x,m,t)
            obs = lru_cache(maxsize=1)(lambda:features(frame))
            predictions[m] = {k:o.advance(last[m],frame,obs)['track'] for k,o in objects[m].items()}
            last[m] = frame
        if t < 9:
            continue
        truth = load(t,True)
        for m in modes:
            mask = transform(truth,m,t,True)
            for k, point in predictions[m].items():
                result = guess(mask,k,point)
                visible = bool(np.any(mask == k))
                stats[m][0 if t < 14 else 1 if t == 14 else 2] += [
                    visible, result == 'correct', not visible, not visible and result == 'abstain']
    return {m:s.tolist() for m,s in stats.items()}


if __name__ == '__main__':
    import cv2
    cv2.setNumThreads(1)
    cv2.setRNGSeed(11)
    with open(sys.argv[1],'rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest() != SOURCE:
            raise ValueError('invalid DAVIS archive')
    with zipfile.ZipFile(sys.argv[1]) as z:
        scenes = z.read('DAVIS/ImageSets/2017/val.txt').decode().split()
        print('PT11AI STRESS '+json.dumps({s:probe(z,s) for s in scenes},separators=(',',':')))
