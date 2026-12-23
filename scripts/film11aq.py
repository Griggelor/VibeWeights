"""Causal, person-disjoint IXMAS motion forecasting from the verified archive.

Each example uses 16 observed frames followed by five future frames. Features
contain eight time-sampled coarse appearance maps and eight coarse motion maps;
target and persistence are mean absolute frame differences on matching five-frame
windows. Manifest event hashes group all camera views of the same recording.
Camera max is held out of training and development and occurs only in test.
"""
import hashlib
import json
import re
import zipfile

import numpy as np
from video11ah import decode, sha
from views11ah import SOURCE

_PATTERN = re.compile(r'EXP_([A-Za-z]+)(\d+)_(\d+)_(.+?)_cam(\d+)_frames_(\d+)_(\d+)\.avi$', re.I)


def _grid(images):
    """Average 48x64 images into 4x8 grids, keeping leading axes."""
    return images.reshape(*images.shape[:-2], 4, 12, 8, 8).mean(axis=(-3, -1))


def motion(frames):
    """Mean pixelwise motion magnitude within a five-frame window."""
    f = np.asarray(frames, dtype=np.float32) / 255.0
    return _grid(np.abs(np.diff(f, axis=0))).mean(axis=0).reshape(32)


def features(prefix):
    """512 values, all computed from the 16 observed frames alone."""
    f = np.asarray(prefix, dtype=np.float32) / 255.0
    # Include the last frame explicitly. Motion bins cover every transition.
    appearance = _grid(f[np.linspace(0, 15, 8).astype(int)])
    delta = _grid(np.abs(np.diff(f, axis=0)))
    temporal = np.stack([part.mean(axis=0) for part in np.array_split(delta, 8)])
    return np.concatenate((appearance.reshape(-1), temporal.reshape(-1)))


def load(path='views.zip'):
    if sha(path) != SOURCE:
        raise ValueError('unexpected EPFL archive')
    with zipfile.ZipFile(path) as archive:
        entries = []
        identities = set()
        for name in sorted(archive.namelist()):
            if not name.lower().endswith('.avi'):
                continue
            match = _PATTERN.search(name)
            if not match:
                raise ValueError('unexpected video name: ' + name)
            actor, take, label, action, camera, start, end = match.groups()
            # Match episodes11ah's event grouping, independent of camera.
            event = (actor, take, int(label), start, end)
            identity = (event, int(camera))
            if identity in identities:
                raise ValueError('duplicate event view')
            identities.add(identity)
            entries.append((name, event, int(camera)))
        actors = sorted({event[0] for _, event, _ in entries})
        labels = {event[2] for _, event, _ in entries}
        cameras = {camera for _, _, camera in entries}
        if len(actors) != 7 or len(labels) != 11 or len(cameras) < 2:
            raise ValueError('unexpected EPFL subjects, actions, or cameras')
        held_camera = max(cameras)
        rows = {s: [[], [], [], []] for s in ('train', 'dev', 'test')}
        for name, event, camera in entries:
            person = actors.index(event[0])
            split = 'train' if person < 4 else 'dev' if person == 4 else 'test'
            if camera == held_camera and split != 'test':
                continue
            frames = decode(archive.read(name))
            if frames.ndim != 3 or frames.shape[1:] != (48, 64):
                raise ValueError('unexpected decoded frame shape')
            event_hash = hashlib.sha256(json.dumps(event, separators=(',', ':')).encode()).hexdigest()
            for start in range(0, len(frames) - 20, 21):
                prefix = frames[start:start + 16]
                future = frames[start + 16:start + 21]
                x, target, last, manifest = rows[split]
                x.append(features(prefix))
                target.append(motion(future))
                last.append(motion(prefix[-5:]))
                manifest.append([person, camera, event_hash, start + 16])
    result = {}
    for split, (x, target, last, manifest) in rows.items():
        if not x:
            raise ValueError('empty split: ' + split)
        result[split] = (np.stack(x), np.stack(target), np.stack(last), manifest)
    if not any(row[1] == held_camera for row in result['test'][3]):
        raise ValueError('missing held-out camera in test')
    return result
