"""Paired, multi-sensor activity episodes with subject-separated splits.

These activities are outside AO's activity classes. AM origin used SOURCE on
persons 1-6 and torso windows, so those events are not novel relative to AM.
The manifest is for auditing; it must not be supplied to the learner.
"""
import hashlib
import io
import zipfile

import numpy as np

from material11am import HASH, SOURCE, vector
from vibeweights.course11ai import require

ACTIVITIES = SOURCE
COLUMNS = (0, 9, 18, 27, 36)
SPLITS = {'explore': ((1, 2, 3, 4), 30),
          'witness': ((5, 6), 12),
          'sealed': ((7, 8), 30)}


def episodes(split):
    """Return (features, audit manifest); each row contains two adjacent windows."""
    require(split in SPLITS, 'invalid split')
    with open('activities.zip', 'rb') as f:
        require(hashlib.file_digest(f, 'sha256').hexdigest() == HASH, 'archive drift')
    people, pairs = SPLITS[split]
    # Each exploration block has five pairs for every person and activity.
    blocks = range(6) if split == 'explore' else (None,)
    manifest = []
    rng = np.random.default_rng(11011)
    for block in blocks:
        firsts = range(1, 61, 2) if block is None else range(1 + 10 * block, 11 + 10 * block, 2)
        rows = [[int(a), int(p), int(s)] for a in ACTIVITIES for p in people
                for s in firsts if s <= 2 * pairs]
        if block is not None:
            rows = [rows[i] for i in rng.permutation(len(rows))]
        manifest.extend(rows)
    events = [(a, p, s + d) for a, p, s in manifest for d in (0, 1)]
    require(len(events) == len(set(events)), 'duplicate event')
    signals = []
    with zipfile.ZipFile('activities.zip') as archive:
        for a, p, s in manifest:
            for segment in (s, s + 1):
                path = f'data/a{a:02}/p{p}/s{segment:02}.txt'
                data = np.loadtxt(io.BytesIO(archive.read(path)), delimiter=',')
                require(data.shape == (125, 45) and np.isfinite(data).all(), 'bad sensor')
                signals.extend(data[:, start:start + 6].T for start in COLUMNS)
    x = vector(signals).reshape(len(manifest), 2, len(COLUMNS), 512)
    return x, manifest
