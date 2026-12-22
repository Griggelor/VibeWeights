"""MOT16 temporal-look reacquisition. Ground truth is used only for sampling and scoring."""
from collections import Counter, defaultdict
from functools import lru_cache
import hashlib
import io
import json
import sys
import zipfile

import numpy as np
import track11aj as aj

METHODS = ('previous', 'single', 'multiple')
TIMES = ('return', 'plus5', 'plus15')
BEAM = 8


def unary(anchor, prior, reference, elapsed, boxes, features):
    if not len(boxes):
        return np.empty(0)
    center = lambda b: b[..., :2] + .5 * b[..., 2:]
    anticipated = center(anchor) + (center(anchor) - center(prior)) * min(elapsed, 30) / 5.
    distance = np.linalg.norm(center(boxes) - anticipated, axis=1) / max(10., anchor[3])
    motion = np.exp(-distance / (.55 + .025 * elapsed) - np.abs(np.log(boxes[:, 3] / anchor[3])))
    return .7 * (features @ reference) + .3 * motion


def links(old_boxes, old_features, boxes, features, elapsed):
    """Appearance and displacement consistency between observations, without identity labels."""
    if not len(old_boxes) or not len(boxes):
        return np.empty((len(old_boxes), len(boxes)))
    centers = lambda b: b[:, :2] + .5 * b[:, 2:]
    distance = np.linalg.norm(centers(old_boxes)[:, None] - centers(boxes)[None, :], axis=2)
    scale = np.maximum(10., old_boxes[:, 3, None])
    geometry = np.abs(np.log(boxes[None, :, 3] / old_boxes[:, 3, None]))
    motion = np.exp(-distance / scale / (.55 + .025 * elapsed) - geometry)
    return .7 * (old_features @ features.T) + .3 * motion


def beam_path(anchor, prior, reference, observations, width):
    """Keep distinct paths from the hidden frame through the +5 observation."""
    costs = Counter()
    t0, b0, f0 = observations[0]
    first = unary(anchor, prior, reference, t0, b0, f0)
    costs['unary_scores'] += len(first)
    paths = [(float(first[i]), (int(i),)) for i in np.argsort(-first, kind='stable')[:width]]
    for pos in range(1, 3):
        elapsed, boxes, features = observations[pos]
        _, old_boxes, old_features = observations[pos - 1]
        current = unary(anchor, prior, reference, elapsed, boxes, features)
        costs['unary_scores'] += len(current)
        if not paths or not len(boxes):
            paths = []
            break
        old_idx = np.array([path[-1] for _, path in paths])
        transition = links(old_boxes[old_idx], old_features[old_idx], boxes, features,
                           elapsed - observations[pos - 1][0])
        costs['link_scores'] += transition.size
        options = [(score + .5 * float(current[j]) + .5 * float(transition[i, j]), path + (j,))
                   for i, (score, path) in enumerate(paths) for j in range(len(boxes))]
        options.sort(key=lambda x: -x[0])
        paths = options[:width]
    if not paths:
        return (None, None, None), costs
    path = paths[0][1]
    selected = [observations[1][1][path[1]], observations[2][1][path[2]]]
    # The +15 frame is consulted only after the earlier choices are fixed.
    elapsed, boxes, features = observations[3]
    _, old_boxes, old_features = observations[2]
    if len(boxes):
        scores = .5 * unary(anchor, prior, reference, elapsed, boxes, features)
        transition = links(old_boxes[path[2]:path[2]+1], old_features[path[2]:path[2]+1],
                           boxes, features, elapsed - observations[2][0])[0]
        costs['unary_scores'] += len(scores)
        costs['link_scores'] += len(transition)
        selected.append(boxes[int(np.argmax(scores + .5 * transition))])
    else:
        selected.append(None)
    return selected, costs


def evaluate(tracks, by_time, candidates, load):
    stats = {m: {t: Counter() for t in TIMES} for m in METHODS}
    coverage = {t: Counter() for t in TIMES}
    conditional = {m: Counter() for m in METHODS}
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
            observations = [(t-start, *candidates(t)) for t in (hidden, *times)]
            chosen = {}
            chosen['previous'] = []
            for elapsed, boxes, features in observations[1:]:
                chosen['previous'].append(aj.locate(anchor, prior, ref, elapsed, boxes, features)['combined'])
                costs['previous']['unary_scores'] += len(boxes)
            for mode, width in [('single', 1), ('multiple', BEAM)]:
                chosen[mode], spent = beam_path(anchor, prior, ref, observations, width)
                costs[mode].update(spent)
            for idx, (tag, t) in enumerate(zip(TIMES, times)):
                boxes = observations[idx+1][1]
                target = track[t][0]
                available = bool(aj.iou(boxes, target).max(initial=0) >= .4)
                coverage[tag]['available' if available else 'missing'] += 1
                others = np.array([b for j, b in by_time[t].items() if j != k]).reshape(-1, 4)
                for mode in METHODS:
                    result = aj.score(chosen[mode][idx], target, others)
                    stats[mode][tag][result] += 1
                    if tag == 'return' and available:
                        conditional[mode][result] += 1
    return dict(events=len(seen), tracks=len({k for k, _ in seen}), paired=paired,
                coverage=coverage, stats=stats, return_given_proposal=conditional, costs=costs)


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
            print('PT11AK TRACK '+json.dumps(sequence(z, root), separators=(',', ':')), flush=True)


if __name__ == '__main__':
    main(sys.argv[1])
