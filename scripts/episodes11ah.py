"""Teacher-side assembly of consent-limited research data. No raw data exported."""
from pathlib import Path
import re
import zipfile
import numpy as np
from video11ah import decode, sha
from views11ah import SOURCE
from photo11ag import samples, encoder
from vibeweights.evidence11ag import EvidenceLedger
from vibeweights.action11ah import feature


def capture(path):
    if sha(path) != SOURCE:
        raise ValueError('unexpected EPFL archive')
    recordings = {}
    seen = set()
    with zipfile.ZipFile(path) as z:
        for name in sorted(z.namelist()):
            if not name.lower().endswith('.avi'):
                continue
            m = re.search(r'EXP_([A-Za-z]+)(\d+)_(\d+)_(.+?)_cam(\d+)_frames_(\d+)_(\d+)\.avi$', name)
            if not m:
                raise ValueError('unexpected name')
            actor, take, label, action, camera, start, end = m.groups()
            frames = decode(z.read(name))
            if len(frames) < 29:
                continue
            key = (actor, take, int(label), start, end)
            if (key,camera) in seen:
                raise ValueError('duplicate view')
            seen.add((key,camera))
            recordings.setdefault(key, {})[int(camera)] = frames[:29].copy()
    actors = sorted({k[0] for k in recordings})
    labels = sorted({k[2] for k in recordings})
    if len(actors) != 7 or len(labels) != 11:
        raise ValueError(('unexpected split', len(actors), labels))
    rows = {k:[] for k in ('train','cal','test')}
    pairs = {k:[] for k in rows}
    for key, views in recordings.items():
        person = actors.index(key[0])
        split = 'train' if person < 4 else 'cal' if person == 4 else 'test'
        label = labels.index(key[2])
        for camera, frames in views.items():
            rows[split].append((label, person, camera, frames))
        if 1 in views and 5 in views:
            pairs[split].append((label, views[1][:24], views[5][:24]))
    return rows, pairs, labels


def photos(work, archive, weights):
    groups, manifest = samples(archive, EvidenceLedger(Path(work)/'journal.jsonl'), extra_eval=32)
    train = groups['train']
    test = [r for i,r in enumerate(groups['eval']) if i % 80 >= 64]
    if len(test) != 80:
        raise ValueError('wrong new photo count')
    net = encoder(weights)
    def xy(rows):
        return net([r[0] for r in rows]).astype(float), np.array([r[1] for r in rows])
    return xy(train), xy(test), manifest


def help_inputs(pairs):
    """Factorial preview conditions and independent teacher targets, grouped by episode."""
    rows = []
    for label, scene, second in pairs:
        for coarse in (False, True):
            for blocked in (False, True):
                f = scene[4:24].copy()
                if coarse:
                    f = f[:,::2,::2].repeat(2, 1).repeat(2, 2)
                if blocked:
                    f[:, 6:42, 16:48] = 128
                measures = [feature(v)[0] for v in (f, second[4:24], scene[:20])]
                rows.append((measures, label, coarse, float(np.std(f[:,16:32,24:40]))))
    if not rows:
        raise ValueError('missing camera pairs')
    return tuple(np.stack(a) for a in zip(*rows))
