"""KTH transfer clips for the EPFL motion expert.

The archive hashes and subject partitions are inherited from video11ah. Clips
are sampled across the whole recording, including intervals outside action
annotations. Each clip contains 32 visible frames and five future frames.
"""
import hashlib
import json
from pathlib import Path
import re
import zipfile

import numpy as np

from film11aq import features, motion
from video11ah import CLASSES, DATA, SPLITS, decode, sha


def starts(length):
    """All nonoverlapping 37-frame clips anchored at frame zero."""
    return range(0, length - 36, 37)


def block_summary(frames):
    """Return mean normalized motion and horizontal motion-centroid velocity.

    Velocity is the change in transition-difference centroid between the first
    and fourth transitions, divided by three, in pixels per transition.
    A zero-mass transition has zero velocity for the whole block.
    """
    f = np.asarray(frames, dtype=np.float32) / 255.0
    delta = np.abs(np.diff(f, axis=0))
    magnitude = float(delta.mean())
    columns = delta.sum(axis=1)
    masses = columns.sum(axis=1)
    if masses[0] == 0 or masses[-1] == 0:
        velocity = 0.0
    else:
        positions = columns[[0, -1]] @ np.arange(f.shape[2], dtype=np.float32)
        velocity = float((positions[1] / masses[-1] - positions[0] / masses[0]) / 3)
    return magnitude, velocity


def event_label(past, future):
    """Label future change with fixed thresholds, independent of model output."""
    pm, pv = block_summary(past)
    fm, fv = block_summary(future)
    if pm < 0.01 and fm >= 0.02:
        return 1
    if pm >= 0.02 and fm < 0.01:
        return 2
    if pm >= 0.01 and fm >= 0.01 and abs(pv) >= 0.5 and abs(fv) >= 0.5 and pv * fv < 0:
        return 3
    return 0


def descriptors(visible):
    """AR descriptors followed by past-only horizontal direction summaries."""
    from film11ar import descriptors as ar_descriptors
    _, recent_v = block_summary(visible[-5:])
    _, earlier_v = block_summary(visible[-10:-5])
    return np.concatenate((ar_descriptors(visible), np.asarray(
        [recent_v, earlier_v, recent_v - earlier_v], dtype=np.float32)))


def load(root):
    root = Path(root)
    checksums = json.loads((DATA / 'kth.json').read_text())
    for name in CLASSES:
        archive = name + '.zip'
        if sha(root / archive) != checksums[archive]:
            raise ValueError('changed source ' + archive)
    rows = {s: [[], [], [], [], [], []] for s in ('train', 'dev', 'test')}
    seen = set()
    for name in CLASSES:
        pattern = re.compile(r'person(\d+)_' + name + r'_d([1-4])(?:_uncomp)?\.avi$', re.I)
        with zipfile.ZipFile(root / (name + '.zip')) as archive:
            for filename in sorted(archive.namelist()):
                match = pattern.search(filename)
                if not match:
                    continue
                person, view = map(int, match.groups())
                matches = [s for s, people in SPLITS.items() if person in people]
                if len(matches) != 1:
                    raise ValueError('unknown or overlapping subject: ' + str(person))
                split = 'dev' if matches[0] == 'cal' else matches[0]
                raw = archive.read(filename)
                signature = hashlib.sha256(raw).hexdigest()
                if signature in seen:
                    raise ValueError('duplicate recording')
                seen.add(signature)
                frames = decode(raw)
                if frames.ndim != 3 or frames.shape[1:] != (48, 64):
                    raise ValueError('unexpected decoded frame shape')
                x, y, last, manifest, desc, events = rows[split]
                for start in starts(len(frames)):
                    visible = frames[start:start + 32]
                    x.append(features(visible[-16:]))
                    y.append(motion(frames[start + 32:start + 37]))
                    last.append(motion(visible[-5:]))
                    manifest.append([person, view, signature, start + 32])
                    desc.append(descriptors(visible))
                    events.append(event_label(visible[-5:], frames[start + 32:start + 37]))
    result = {}
    for split, (x, y, last, manifest, desc, events) in rows.items():
        if not x:
            raise ValueError('empty split: ' + split)
        result[split] = (np.stack(x), np.stack(y), np.stack(last), manifest, np.stack(desc), np.asarray(events, dtype=np.int8))
    return result
