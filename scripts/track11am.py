"""Leave-one-scene-out value of local search after natural occlusion."""
from collections import Counter, defaultdict
from functools import lru_cache
import hashlib
import io
import json
import sys
import zipfile

import numpy as np
import track11aj as aj
import track11al as al

# A hit is worth one, a foreign match costs one, and each region descriptor
# costs 0.001. Misses and abstentions have zero reward.
PRICE = .001
REWARD = {'hit': 1., 'other': -1., 'miss': 0., 'abstain': 0.}


def fit(records):
    if not records:
        return {'fallback': 0., 'table': {}}
    def mean(rows):
        return sum(REWARD[r['search']] - REWARD[r['base']] - PRICE*r['work'] for r in rows)/len(rows)
    return {'fallback': mean(records), 'table': {str(c): mean([r for r in records if r['context'] == c])
            for c in sorted({r['context'] for r in records})}}


def wants_search(policy, context):
    return policy['table'].get(str(context), policy['fallback']) > 0


def summarize(records, policy):
    out = {m: Counter() for m in ('learned', 'previous', 'search')}
    for r in records:
        for name in out:
            use = name == 'search' or (name == 'learned' and wants_search(policy, r['context']))
            outcome = r['search'] if use else r['base']
            out[name][outcome] += 1
            out[name]['n'] += 1
            out[name]['searches'] += int(use and r['eligible'])
            out[name]['region_descriptors'] += r['work'] if use else 0
            out[name]['utility'] += REWARD[outcome] - (PRICE*r['work'] if use else 0)
    for c in out.values():
        c['utility'] = round(c['utility'], 4)
    return out


def sequence(z, root):
    import cv2
    tracks, by_time, det = defaultdict(dict), defaultdict(dict), defaultdict(list)
    for row in np.loadtxt(io.BytesIO(z.read(root+'/gt/gt.txt')), delimiter=',', ndmin=2):
        if row[6] == 1 and row[7] == 1:
            t, k = map(int, row[:2]); box = row[2:6] - [1, 1, 0, 0]
            tracks[k][t] = box, row[8]; by_time[t][k] = box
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
    records = []
    events = 0
    timeline = defaultdict(list)
    for k, track in tracks.items():
        episodes = list(aj.episodes(track))
        if not episodes:
            continue
        # First eligible occlusion per identity prevents duplicate frame weighting.
        start, hidden, back = episodes[0]; events += 1
        anchor, prior = track[start][0], track[start-5][0]
        ref = aj.describe(load(start), anchor)
        for t in sorted(t for t in track if t >= hidden):
            timeline[t].append((k,start,anchor,prior,ref))
    for t in sorted(timeline):
        boxes, features = candidates(t)
        for k,start,anchor,prior,ref in timeline[t]:
            base = aj.locate(anchor, prior, ref, t-start, boxes, features)['combined']
            eligible = base is None
            # Inputs available before the optional search, no annotations or return time.
            context = 2*int(eligible) + int(t-start > 30)
            search, n = (al.choose_region(anchor, prior, ref, t-start, load(t)) if eligible else (base, 0))
            others = np.array([b for j, b in by_time[t].items() if j != k]).reshape(-1, 4)
            records.append({'context': context, 'base': aj.score(base, tracks[k][t][0], others),
                            'search': aj.score(search, tracks[k][t][0], others), 'work': n, 'eligible': eligible})
    return records, {'events': events, 'frames': len(records), 'shared_work': dict(work)}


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
        data = {root: sequence(z, root) for root in roots}
    for root in roots:
        records, meta = data[root]
        training = [r for other in roots if other != root for r in data[other][0]]
        policy = fit(training)
        result = {'scene': root.split('/')[-1], **meta, 'calibration_scenes': len(roots)-1,
                  'calibration_frames': len(training), 'price_per_descriptor': PRICE,
                  'policy': policy, 'stats': summarize(records, policy),
                  'deadline': 'same frame', 'window': 'first hidden frame through last annotated frame'}
        print('PT11AM TRACK '+json.dumps(result, separators=(',', ':'), allow_nan=False), flush=True)

if __name__ == '__main__':
    main(sys.argv[1])
