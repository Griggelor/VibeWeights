"""MOT16 matched-delay baselines and conditional local region search."""
from collections import Counter, defaultdict
from functools import lru_cache
import hashlib
import io
import json
import sys
import zipfile

import numpy as np
import track11aj as aj
import track11ak as ak

TAGS = ('return', 'plus5', 'plus15')
METHODS = ('previous', 'multiple', 'region')


def regions(anchor, prior, elapsed, shape):
    """Fixed local search around predicted center, independent of annotations."""
    h, w = shape[:2]
    center = anchor[:2] + anchor[2:] / 2
    velocity = (anchor[:2] + anchor[2:] / 2 - prior[:2] - prior[2:] / 2) / 5
    center = center + velocity * min(elapsed, 30)
    boxes = []
    for scale in (.8, 1., 1.2):
        size = anchor[2:] * scale
        for dy in (-1., -.5, 0., .5, 1.):
            for dx in (-1., -.5, 0., .5, 1.):
                xy = center + np.array([dx, dy]) * anchor[3] - size / 2
                if xy[0] >= 0 and xy[1] >= 0 and xy[0] + size[0] <= w and xy[1] + size[1] <= h:
                    boxes.append(np.r_[xy, size])
    return np.array(boxes).reshape(-1, 4)


def choose_region(anchor, prior, ref, elapsed, frame, describe=aj.describe):
    boxes = regions(anchor, prior, elapsed, frame.shape)
    if not len(boxes):
        return None, 0
    features = np.array([describe(frame, b) for b in boxes])
    scores = ak.unary(anchor, prior, ref, elapsed, boxes, features)
    best = int(np.argmax(scores))
    return (boxes[best] if scores[best] >= .75 else None), len(boxes)


def evaluate(tracks, by_time, candidates, load):
    stats = {m: {tag: Counter() for tag in TAGS} for m in METHODS}
    coverage = {tag: Counter() for tag in TAGS}
    costs = {m: Counter() for m in METHODS}
    seen = set()
    paired = 0
    for k, track in tracks.items():
        for start, hidden, back in aj.episodes(track):
            if (k, back) in seen:
                continue
            seen.add((k, back))
            times = (back, back + 5, back + 15)
            if not all(t in track and track[t][1] >= .65 for t in times):
                continue
            paired += 1
            anchor, prior = track[start][0], track[start-5][0]
            ref = aj.describe(load(start), anchor)
            obs = [(t-start, *candidates(t)) for t in (hidden, *times)]
            multiple, spent = ak.beam_path(anchor, prior, ref, obs, ak.BEAM)
            costs['multiple'].update(spent)
            for i, (tag, t) in enumerate(zip(TAGS, times)):
                elapsed, boxes, features = obs[i+1]
                previous = aj.locate(anchor, prior, ref, elapsed, boxes, features)['combined']
                costs['previous']['unary_scores'] += len(boxes)
                costs['region']['unary_scores'] += len(boxes)
                selected = previous
                if selected is None:
                    costs['region']['searches'] += 1
                    selected, n = choose_region(anchor, prior, ref, elapsed, load(t))
                    costs['region']['region_descriptors'] += n
                chosen = {'previous': previous, 'multiple': multiple[i], 'region': selected}
                target = track[t][0]
                others = np.array([b for j, b in by_time[t].items() if j != k]).reshape(-1, 4)
                coverage[tag]['available' if aj.iou(boxes, target).max(initial=0) >= .4 else 'missing'] += 1
                for method, box in chosen.items():
                    stats[method][tag][aj.score(box, target, others)] += 1
    return dict(events=len(seen), tracks=len({k for k, _ in seen}), paired=paired,
                delay_frames={'return': 5, 'plus5': 5, 'plus15': 15},
                coverage=coverage, stats=stats, costs=costs)


def sequence(z, root):
    import cv2
    tracks, by_time, det = defaultdict(dict), defaultdict(dict), defaultdict(list)
    for row in np.loadtxt(io.BytesIO(z.read(root+'/gt/gt.txt')), delimiter=',', ndmin=2):
        if row[6] == 1 and row[7] == 1:
            t, k = map(int, row[:2])
            box = row[2:6] - [1, 1, 0, 0]
            tracks[k][t] = box, row[8]
            by_time[t][k] = box
    for row in np.loadtxt(io.BytesIO(z.read(root+'/det/det.txt')), delimiter=',', ndmin=2):
        if row[6] >= -1 and np.all(row[4:6] > 0):
            det[int(row[0])].append((row[6], row[2:6] - [1, 1, 0, 0]))
    work = Counter()
    @lru_cache(maxsize=6)
    def load(t):
        work['frame_decodes'] += 1
        return cv2.imdecode(np.frombuffer(z.read(root+f'/img1/{t:06d}.jpg'), np.uint8), cv2.IMREAD_COLOR)
    @lru_cache(maxsize=40)
    def candidates(t):
        boxes = np.array([b for _, b in sorted(det[t], key=lambda p: -p[0])[:150]]).reshape(-1, 4)
        work['candidate_descriptors'] += len(boxes)
        return boxes, np.array([aj.describe(load(t), b) for b in boxes]).reshape(-1, 648)
    result = evaluate(tracks, by_time, candidates, load)
    work['anchor_descriptors'] = result['paired']
    result.update(scene=root.split('/')[-1], shared_work=work)
    return result


def main(path):
    import cv2
    cv2.setNumThreads(1)
    with open(path, 'rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != aj.SOURCE:
            raise ValueError('unexpected MOT16 archive')
    with zipfile.ZipFile(path) as z:
        roots = sorted(n[:-10] for n in z.namelist() if n.startswith('train/') and n.endswith('/gt/gt.txt'))
        if len(roots) != 7:
            raise ValueError('unexpected MOT16 split')
        for root in roots:
            print('PT11AL TRACK '+json.dumps(sequence(z, root), separators=(',', ':')), flush=True)


if __name__ == '__main__':
    main(sys.argv[1])
