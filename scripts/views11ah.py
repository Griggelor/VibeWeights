"""Independent, actor-disjoint EPFL IXMAS experiment. No KTH weights or answers."""
from pathlib import Path
import re
import sys
import zipfile
import json
import numpy as np
from video11ah import decode, sha, DATA
from vibeweights.action11ah import feature, Readout

SOURCE = '6eb3ca8b83e6e23396fa400b5d89aba643a4b5a2d9caa271ae916dd44d386e01'


def load(path):
    if sha(path) != SOURCE:
        raise ValueError('unexpected EPFL archive')
    dataset = {}
    skipped = 0
    with zipfile.ZipFile(path) as z:
        for name in sorted(z.namelist()):
            if not name.lower().endswith('.avi'):
                continue
            m = re.search(r'EXP_([A-Za-z]+)(\d+)_(\d+)_(.+?)_cam(\d+)_frames_(\d+)_(\d+)\.avi$', name)
            if not m:
                skipped += 1
                continue
            actor, take, label, action, camera, start, end = m.groups()
            frames = decode(z.read(name))
            if len(frames) < 20:
                skipped += 1
                continue
            key = (actor, take, int(label), start, end)
            dataset.setdefault(key, {})[int(camera)] = feature(frames[:20])[0]
    return dataset, skipped


def run(path):
    data, skipped = load(path)
    actors = sorted({k[0] for k in data})
    labels = sorted({k[2] for k in data})
    if len(actors) < 5 or len(labels) < 6:
        raise ValueError(('incomplete collection', len(actors), labels))
    counts = dict(same=0, new=0, combined=0, total=0)
    by_actor = []
    for actor in actors:
        x, y = [], []
        for key, views in data.items():
            if key[0] != actor:
                for cam, v in views.items():
                    if cam in (1, 2, 3, 4):
                        x.append(v)
                        y.append(labels.index(key[2]))
        head = Readout().fit(np.stack(x), np.eye(len(labels))[y])
        test = [(key, v) for key,v in data.items() if key[0] == actor and 1 in v and 5 in v]
        if not test:
            continue
        truth = np.array([labels.index(k[2]) for k,_ in test])
        a,b = [head.scores(np.stack([v[j] for _,v in test])) for j in (1,5)]
        row = dict(total=len(test), same=int((a.argmax(1) == truth).sum()),
                   new=int((b.argmax(1) == truth).sum()), combined=int(((a+b).argmax(1) == truth).sum()))
        for k in row:
            counts[k] += row[k]
        by_actor.append(row)
    if not counts['total']:
        raise ValueError('no paired views')
    return dict(actors=len(actors), labels=labels, recordings=len(data), skipped=skipped,
                counts=counts, by_actor=by_actor, archive=SOURCE)


if __name__ == '__main__':
    result = run(sys.argv[1])
    print('PT11AH VIEWS '+json.dumps(result, sort_keys=True))
    ref = DATA/'views.json'
    if ref.exists() and json.loads(ref.read_text()) != result:
        raise ValueError('archive drift')
