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
    """At most eight evenly spaced, nonoverlapping 37-frame clips."""
    count = min(8, length // 37)
    if not count:
        return []
    if count == 1:
        return [(length - 37) // 2]
    return np.linspace(0, length - 37, count, dtype=int).tolist()


def descriptors(visible):
    """Causal summary of the 32 visible frames, beginning with recent motion."""
    f = np.asarray(visible, dtype=np.float32) / 255.0
    delta = np.abs(np.diff(f, axis=0)).mean(axis=(1, 2))
    return np.asarray([delta[-4:].mean(), delta.mean(), delta[:15].mean(),
                       delta[15:].mean(), delta.std(), f[-1].mean(),
                       f[-1].std(), delta[-4:].mean() - delta[:4].mean()],
                      dtype=np.float32)


def load(root):
    root = Path(root)
    checksums = json.loads((DATA / 'kth.json').read_text())
    for name in CLASSES:
        archive = name + '.zip'
        if sha(root / archive) != checksums[archive]:
            raise ValueError('changed source ' + archive)
    rows = {s: [[], [], [], [], []] for s in ('train', 'dev', 'test')}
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
                x, y, last, manifest, desc = rows[split]
                for start in starts(len(frames)):
                    visible = frames[start:start + 32]
                    x.append(features(visible[-16:]))
                    y.append(motion(frames[start + 32:start + 37]))
                    last.append(motion(visible[-5:]))
                    manifest.append([person, view, signature, start + 32])
                    desc.append(descriptors(visible))
    result = {}
    for split, (x, y, last, manifest, desc) in rows.items():
        if not x:
            raise ValueError('empty split: ' + split)
        result[split] = (np.stack(x), np.stack(y), np.stack(last), manifest, np.stack(desc))
    return result
