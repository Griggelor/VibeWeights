"""Causal prefix prediction on Breakfast. Names and future annotations stay teacher-side."""
from collections import Counter, defaultdict
from pathlib import PurePosixPath
import hashlib
import io
import json
import sys
import tarfile
import numpy as np
from vibeweights.action11ah import feature, grid, Readout

MOVIES = '6d1cf94c225c3edeacf10116a34669f7e688dd89e1525422950b478383c0a420'
LABELS = 'b9929b596a84f92622c2bf690b24b68ccf399cc7edd7254ac3e3fb0848217945'


def check(path, expected):
    with open(path, 'rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != expected:
            raise ValueError('unexpected source')


def annotations(path):
    options = defaultdict(dict)
    with tarfile.open(path, 'r|gz') as z:
        for m in z:
            if not m.isfile() or not m.name.endswith('.txt'):
                continue
            actor, camera, stem = PurePosixPath(m.name).stem.split('_', 2)
            if camera.startswith('stereo'):
                continue
            spans = []
            for line in z.extractfile(m).read().decode().splitlines():
                if not line.strip():
                    continue
                interval, name = line.split()[:2]
                begin, end = map(int, interval.split('-'))
                if name.lower() != 'sil':
                    spans.append((begin, end, name))
            options[actor, stem][camera] = spans
    return {(actor, min(views), stem):views[min(views)] for (actor,stem),views in options.items()}


def windows(spans):
    """Only non-silent actions. One-based inclusive frame indices."""
    for j, (begin, end, _) in enumerate(spans[:-2]):
        if end-begin >= 19 and end >= 20:
            yield end, tuple(s[2] for s in spans[:j+1]), tuple(s[2] for s in spans[j+1:j+3])


def capture(movies, labels):
    import av
    check(movies, MOVIES)
    check(labels, LABELS)
    chosen = annotations(labels)
    rows, rooms, hashes = [], {}, set()
    counts = Counter()
    with tarfile.open(movies, 'r|gz') as z:
        for m in z:
            p = PurePosixPath(m.name)
            if not m.isfile() or p.suffix != '.avi':
                continue
            key = p.parts[-3], p.parts[-2], p.stem
            if key not in chosen:
                continue
            actor = int(key[0][1:])
            spans = chosen.pop(key)
            cuts = list(windows(spans))
            counts['videos'] += 1
            if not cuts:
                continue
            raw = z.extractfile(m).read()
            digest = hashlib.sha256(raw).digest()
            if digest in hashes:
                raise ValueError('duplicate film')
            hashes.add(digest)
            wanted = {i for end, _, _ in cuts for i in range(end-19,end+1)}
            frames = {}
            with av.open(io.BytesIO(raw), format='avi') as stream:
                last = max(wanted)
                for i, frame in enumerate(stream.decode(video=0), 1):
                    if i == 1 or i in wanted:
                        v = frame.reformat(width=64,height=48,format='gray').to_ndarray().copy()
                        if i == 1:
                            rooms.setdefault(actor, []).append(grid(v.astype(float)))
                        if i in wanted:
                            frames[i] = v
                    if i >= last:
                        break
            for end, history, pair in cuts:
                if end not in frames:
                    counts['truncated'] += 1
                    continue
                clip = np.stack([frames[i] for i in range(end-19,end+1)])
                rows.append((actor, history, clip, (pair[0], key[2].split('_',1)[1], pair)))
    counts['unmatched'] = len(chosen)
    if len(rooms) < 40:
        raise ValueError(('insufficient actors', counts))
    # Exclude an entire training actor when the median initial background
    # closely resembles one in s4. This is a conservative proxy, not a room ID.
    actors = sorted(rooms)
    similarity = np.corrcoef([np.median(rooms[a], axis=0) for a in actors])
    excluded = {a for i,a in enumerate(actors) if a < 42 and
                any(similarity[i,j] >= .85 for j,b in enumerate(actors) if b >= 42)}
    counts['excluded_people'] = len(excluded)
    return [r for r in rows if r[0] not in excluded], dict(counts)


def measure(clip, mode, other=None):
    f = clip.astype(float)
    if mode == 'reverse':
        f = f[::-1]
    elif mode == 'cut':
        f = np.concatenate((other[:10], f[10:]))
    elif mode == 'linear':
        f = np.clip(f[-1]+np.arange(-19,1)[:,None,None]*(f[-1]-f[-2]), 0, 255)
    still = grid((f[-1]-f[-1].mean())/(10+f[-1].std()))
    if mode == 'still':
        return still
    v, loc, _ = feature(f)
    return np.concatenate([v, loc, still, grid(f[-1]-f[0])])


def evaluate(rows):
    train = [r for r in rows if r[0] < 42]
    alternatives = defaultdict(Counter)
    for _, h, _, target in train:
        alternatives[h[0]][target[0]] += int(len(h) == 1)
    openers = {a for a, counts in alternatives.items() if sum(v > 0 for v in counts.values()) >= 2}
    # Require ambiguity at this exact prefix, not merely somewhere in the recipe.
    choices = defaultdict(set)
    for _, h, _, target in train:
        choices[h].add(target[0])
    test = [r for r in rows if r[0] >= 42 and r[1][0] in openers and len(choices[r[1]]) >= 2]
    if not train or not test:
        raise ValueError('no ambiguous test cases')
    train.sort(key=lambda r:(r[0], r[1]))
    actions = sorted({a for _, h, _, _ in train for a in h})
    def history(h):
        return np.tile([int(v) for a in actions for v in (a == h[0], a == h[-1], h.count(a))], 3)
    def x(data, mode):
        return np.stack([np.concatenate([history(h), [] if mode == 'past' else
                         measure(f, mode, train[i % len(train)][2])])
                         for i, (_,h,f,_) in enumerate(data)])
    outcomes = {}
    ranges, y = {}, []
    for k in range(3):
        targets = sorted({r[3][k] for r in train})
        ranges[k] = targets
        y.append(np.eye(len(targets))[[targets.index(r[3][k]) for r in train]])
    heads = {mode:Readout().fit(x(train, mode), np.hstack(y)) for mode in ('past','still','movie')}
    def score(mode):
        if mode == 'frequent':
            def top(h,k):
                hist = Counter(r[3][k] for r in train if r[1] == h)
                return sorted(hist, key=lambda a:(-hist[a],a))[0]
            return [[top(r[1], k) for k in range(3)] for r in test]
        s = heads.get(mode, heads['movie']).scores(x(test, mode))
        parts = np.split(s, np.cumsum([len(a) for a in ranges.values()])[:-1], axis=1)
        return [[ranges[k][index] for k,index in enumerate(row)]
                for row in zip(*(a.argmax(1) for a in parts))]
    for mode in ('movie','past','frequent','still','reverse','cut','linear'):
        guesses = score(mode)
        outcomes[mode] = np.array([[a == b for a,b in zip(g,r[3])] for g,r in zip(guesses,test)])
    people = sorted({r[0] for r in test})
    first = np.array([len(r[1]) == 1 for r in test])
    return dict(train=len(train), test=len(test), first=int(first.sum()), openers=sorted(openers),
                people=[len({r[0] for r in train}),len(people)],
                by_actor=[[sum(r[0]==a for r in test)]+[int(u[[r[0]==a for r in test],0].sum())
                           for u in outcomes.values()] for a in people], order=list(outcomes),
                modes={m:dict(hits=v.sum(0).tolist(), first=v[first].sum(0).tolist(),
                       gains=(outcomes['movie'] & ~v).sum(0).tolist(),
                       losses=(~outcomes['movie'] & v).sum(0).tolist()) for m,v in outcomes.items()})


if __name__ == '__main__':
    data, counts = capture(*sys.argv[1:])
    print('PT11AI BREAKFAST '+json.dumps(dict(capture=counts, **evaluate(data)), separators=(',',':')))
