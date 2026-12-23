"""Dense streaming forecasts with annotation-only timing and an optional compute budget."""
import io
import json
from pathlib import Path
import re
from time import perf_counter as clock
from zipfile import ZipFile

import numpy as np
from movie11as import rebuild, previous, movies, SEEDS, Gate, digest, require
from film11as import motion, descriptors, features, decode, DATA, sha, CLASSES, SPLITS


def recordings(root):
    sums = json.loads((DATA/'kth.json').read_text())
    for name, value in sums.items():
        require(sha(root/name) == value, 'KTH drift')
    labels = {}
    pattern = r'person(\d+)_(\w+)_d([1-4])\s+frames\s+(.+)'
    for m in re.finditer(pattern, (root/'00sequences.txt').read_text(errors='replace')):
        p, name, view, text = m.groups()
        labels[int(p), name, int(view)] = [int(a)-1 for a in re.findall(r'(\d+)\s*-\s*\d+', text)]
    for name in CLASSES:
        with ZipFile(root/(name+'.zip')) as z:
            for file in sorted(z.namelist()):
                match = re.search(r'person(\d+)_'+name+r'_d([1-4])(?:_uncomp)?\.avi$', file, re.I)
                if match:
                    p, view = map(int, match.groups())
                    if p in SPLITS['cal']:
                        continue
                    yield ('train' if p in SPLITS['train'] else 'test', p, file,
                           decode(z.read(file)), labels.get((p, name, view), []))
    import av
    for path in [Path('vtest.avi'), *sorted(Path('extra').glob('clip*'))]:
        with av.open(io.BytesIO(path.read_bytes())) as video:
            frames = np.stack([f.reformat(width=64, height=48, format='gray').to_ndarray()
                               for f in video.decode(video=0)])
        if len(frames) >= 69:
            yield path.name, 0, sha(path), frames, []


def panel(sources):
    parts = {}
    for split, person, name, frames, marks in sources:
        seq = parts.setdefault(split, [])
        # Non-overlapping target windows, continuous past. Reset at every film boundary.
        starts = np.arange(64, len(frames)-4, 5)
        if not len(starts):
            continue
        t = clock()
        past = [frames[i-64:i] for i in starts]
        d = np.stack([np.r_[descriptors(f[-32:]), descriptors(f[:32])[:4]] for f in past])
        cheap = np.stack([motion(f[-5:]) for f in past]).astype(float)*8
        smooth = np.stack([motion(f[-16:]) for f in past]).astype(float)*8
        elapsed = clock()-t
        y = np.stack([motion(frames[i:i+5]) for i in starts]).astype(float)*8
        lead = np.array([next((m-i+1 for m in sorted(marks) if i <= m < i+5), 0) for i in starts])
        seq.append((person, name, np.stack([f[-16:] for f in past]), d, cheap, smooth, y, lead, elapsed))
    return parts


def limit(scores, threshold):
    """One credit every four windows, up to four saved. No compulsory spending."""
    credit = 0
    use = np.zeros(len(scores), bool)
    for i, score in enumerate(scores):
        if i % 4 == 3:
            credit = min(4, credit+1)
        if credit and score >= threshold:
            credit -= 1
            use[i] = True
    return use


def stack(records):
    return [np.concatenate([r[j] for r in records]) for j in range(2, 8)]


def assess(seed, parts, deep):
    past, d, cheap, smooth, y, _ = stack(parts['train'])
    target = deep(np.stack([features(f) for f in past]))
    gates = [Gate(seed).fit(d, cheap, alt, y) for alt in (smooth, target)]
    def gain(d, cheap):
        a, b = [g.score(d, cheap) for g in gates]
        return a, b-np.maximum(0., a)
    threshold = max(1.e-12, np.quantile(gain(d, cheap)[1], .75))
    motion_cut = np.quantile(d[:, 0], .75)
    for split, records in parts.items():
        if split == 'train':
            continue
        past, d, cheap, smooth, y, lead = stack(records)
        offsets = np.cumsum([len(r[2]) for r in records])[:-1]
        people = np.repeat([r[0] for r in records], [len(r[2]) for r in records])
        print('PT11AT MATERIAL', json.dumps(dict(seed=seed, split=split, count=len(d),
              files=len(records), signature=digest([r[1] for r in records]), marks=int((lead>0).sum()),
              features_seconds=sum(r[-1] for r in records))), flush=True)
        for arm in ('last', 'fixed', 'motion', 'learned', 'joint'):
            t = clock()
            pred = cheap.copy()
            use = np.zeros(len(d), bool)
            if arm == 'joint' or arm == 'learned':
                a, b = gain(d, cheap)
                pred[a>0] = smooth[a>0]
                if arm == 'joint':
                    use = np.concatenate([limit(s, threshold) for s in np.split(b, offsets)])
            elif arm in ('motion', 'fixed'):
                cut = motion_cut if arm == 'motion' else -np.inf
                use = np.concatenate([limit(s, cut) for s in np.split(d[:, 0], offsets)])
            decision = clock()-t
            mask = digest(use.tolist())
            t = clock()
            if use.any():
                pred[use] = deep(np.stack([features(f) for f in past[use]]))
            compute = clock()-t
            loss = ((pred-y)**2).mean(1)
            event = lead>0
            stats = dict(seed=seed, split=split, arm=arm, calls=int(use.sum()), mask=mask,
                         policy=decision, network=compute, loss=float(loss.mean()),
                         onset=float(loss[event].mean()) if event.any() else None,
                         leads=np.bincount(lead[use & event], minlength=6)[1:].tolist(),
                         by_person={int(p):float(loss[people==p].mean()) for p in np.unique(people)})
            print('PT11AT FORECAST', json.dumps(stats), flush=True)


if __name__ == '__main__':
    raw, prior = movies(), previous('kth')['train']
    parts = panel(recordings(Path('kth')))
    for seed in SEEDS:
        deep, guard = rebuild(seed, raw, prior)
        assess(seed, parts, deep)
        print('PT11AT SEAL', json.dumps([seed, guard()]), flush=True)
