"""Non-commercial KTH research experiment. The evaluator alone sees the future."""
import hashlib
import json
from pathlib import Path
import re
import sys
import zipfile
import numpy as np
from vibeweights.action11ah import Motion, feature, position

CLASSES = ('boxing', 'handclapping', 'handwaving', 'walking', 'jogging', 'running')
SPLITS = {'train': set(range(11, 19)), 'cal': {19, 20, 21, 23, 24, 25, 1, 4},
          'test': {22, 2, 3, 5, 6, 7, 8, 9, 10}}
DATA = Path(__file__).resolve().parents[1]/'docs/evidence/pt11/video11ah'


def sha(path):
    with open(path, 'rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def decode(raw):
    import av
    import io
    with av.open(io.BytesIO(raw), format='avi') as stream:
        return np.stack([f.reformat(width=64, height=48, format='gray').to_ndarray()
                         for f in stream.decode(video=0)])


def recordings(root):
    root = Path(root)
    manifest = json.loads((DATA/'kth.json').read_text())
    for name, value in manifest.items():
        if sha(root/name) != value:
            raise ValueError(f'changed source {name}')
    rows = {}
    pattern = r'person(\d+)_(\w+)_d([1-4])\s+frames\s+(.+)'
    for m in re.finditer(pattern, (root/'00sequences.txt').read_text(errors='replace')):
        person, name, view, spans = m.groups()
        rows[int(person), name, int(view)] = [(int(a)-1, int(b)) for a,b in re.findall(r'(\d+)\s*-\s*(\d+)', spans)]
    seen = set()
    for label, name in enumerate(CLASSES):
        with zipfile.ZipFile(root/(name+'.zip')) as archive:
            for file in sorted(archive.namelist()):
                match = re.search(r'person(\d+)_'+name+r'_d([1-4])(?:_uncomp)?\.avi$', file, re.I)
                if not match:
                    continue
                person, view = map(int, match.groups())
                split, = [s for s, ids in SPLITS.items() if person in ids]
                raw = archive.read(file)
                signature = hashlib.sha256(raw).hexdigest()
                if signature in seen:
                    raise ValueError('duplicate recording')
                seen.add(signature)
                spans = rows.get((person, name, view), [])
                if not spans:
                    print('missing annotation', file, flush=True)
                    continue
                frames = decode(raw)
                for start, end in spans:
                    # Identical horizon, no duration as input, no dependence on frames after t+5.
                    if start < 0 or min(end, len(frames))-start < 29:
                        continue
                    yield split, label, person, view, signature, start, frames[start:start+29].copy()


def batches(root):
    rows = {k:[] for k in SPLITS}
    hashes = {k:set() for k in SPLITS}
    for split, y, person, view, sig, start, frames in recordings(root):
        rows[split].append((y, person, view, frames))
        hashes[split].add(sig)
    for name, group in rows.items():
        people = {r[1] for r in group}
        if people != SPLITS[name] or {r[0] for r in group} != set(range(6)):
            raise ValueError((name, 'incomplete data', people, len(group)))
    summary = {k:dict(n=len(v), files=len(hashes[k]), people=len(SPLITS[k]),
                      classes=np.bincount([r[0] for r in v]).tolist()) for k,v in rows.items()}
    return rows, summary


def prefix(frames, mode, rng, other):
    f = frames[4:24].copy()
    if mode == 'middle':
        return np.repeat(f[10:11], len(f), axis=0)
    if mode == 'last':
        return np.repeat(f[-1:], len(f), axis=0)
    if mode == 'reverse':
        return f[::-1]
    if mode == 'shuffle':
        return f[rng.permutation(len(f))]
    if mode == 'earlier':
        return frames[:20].copy()
    if mode == 'occlusion':
        f[:, 10:34, 24:40] = 128
    if mode == 'cut':
        f[:10] = other[4:14]
    return f


def visible(rows, mode='normal'):
    rng = np.random.default_rng(1178)
    others = rng.permutation(len(rows))
    return [feature(prefix(r[3][:24], mode, rng, rows[j][3][:24])) for r,j in zip(rows, others)]


def targets(rows):
    return np.array([r[0] for r in rows]), np.array([position(r[3][24:29]) for r in rows])


def benchmark(rows):
    train = visible(rows['train'])
    y, future = targets(rows['train'])
    pupil = Motion().fit(train, np.eye(1+max(r[0] for rs in rows.values() for r in rs))[y], future)
    result = {}
    for mode in ('normal', 'middle', 'last', 'reverse', 'shuffle', 'earlier', 'occlusion', 'cut'):
        exam = rows['test']
        scores, still, forecast, current = pupil.predict(visible(exam, mode))
        truth, future = targets(exam)
        pred = scores.argmax(1)
        if mode in ('middle', 'last'):
            pred = still.argmax(1)  # independently trained still model
        result[mode] = dict(correct=int((pred == truth).sum()), n=len(pred),
                            error=round(float(np.abs(forecast-future).mean()), 6),
                            hold=round(float(np.abs(current-future).mean()), 6))
        if mode == 'normal':
            result[mode]['confusion'] = np.bincount(scores.shape[1]*truth+pred, minlength=scores.shape[1]**2).reshape(scores.shape[1],-1).tolist()
            result[mode]['people'] = {str(person): [int((pred[mask] == truth[mask]).sum()), int(mask.sum())]
                                      for person in sorted({r[1] for r in exam})
                                      for mask in [np.array([r[1] == person for r in exam])]}
    return result


if __name__ == '__main__':
    rows, counts = batches(sys.argv[1])
    result = dict(counts=counts, panels=benchmark(rows))
    print("PT11AH VIDEO "+json.dumps(result, sort_keys=True))
    ref = DATA/"video.json"
    if ref.exists() and json.loads(ref.read_text()) != result:
        raise ValueError("archive drift")
