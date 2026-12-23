"""Disjoint picture practice and subject-separated activity windows for PT11AN."""
import gzip
import hashlib
import io
import json
import zipfile

import numpy as np

from material11al import FILES, images as old_images
from material11am import HASH, TARGET, SOURCE, pictures as am_pictures, vector
from vibeweights.course11ai import pack, require

IMAGE_CLASSES = ((0, 1, 2, 3, 4, 5), (1, 5, 6, 7, 8, 9))
ACTIVITIES = (TARGET, (7, 8, 11, 13, 14, 16))
PEOPLE = ((1, 2, 3, 4), (5, 6), (5, 6), (7, 8))
COUNTS = (64, 8, 16, 32)  # per class
# Left arm and left leg, then torso and right leg on other activities.
COLUMNS = ((18, 36), (0, 27))
SEGMENTS = (((*range(1, 17),), (*range(17, 21), *range(37, 41),
                                     *range(57, 61), *range(21, 25))),
            ((*range(1, 17),), (*range(17, 33),)))


def _pictures(stage, log):
    previous = []
    old_images(previous)
    am_pictures(previous)
    seen = {r[-1] for r in previous}
    selected = None
    # Always reserve stage 0 first so stage 1 is independent of call order.
    for current in range(stage + 1):
        parts = []
        for part, n in enumerate(COUNTS):
            split = 't10k' if part == 3 else 'train'
            with gzip.open(split + '-images-idx3.gz') as f:
                pixels = np.frombuffer(f.read(), np.uint8, offset=16).reshape(-1, 28, 28)
            with gzip.open(split + '-labels-idx1.gz') as f:
                labels = np.frombuffer(f.read(), np.uint8, offset=8)
            rows = []
            for k, label in enumerate(IMAGE_CLASSES[current]):
                count = 0
                for i in np.flatnonzero(labels == label):
                    p = pixels[i]
                    digest = hashlib.sha256(p.tobytes()).hexdigest()
                    if digest in seen:
                        continue
                    seen.add(digest)
                    if current == stage:
                        log.append(['image', part, k, int(i), digest])
                    rows.append(p.reshape(14, 2, 14, 2).mean((1, 3)).ravel())
                    count += 1
                    if count == n:
                        break
                require(count == n, 'missing pictures')
            parts.append((pack(rows), np.repeat(np.arange(6), n)))
        selected = parts
    return selected


def _motion(archive, stage, channel, log):
    parts = []
    start = COLUMNS[stage][channel]
    segments = SEGMENTS[stage][channel]
    for part, (people, n) in enumerate(zip(PEOPLE, COUNTS)):
        require(n % len(people) == 0, 'unbalanced subjects')
        signals = []
        for k, activity in enumerate(ACTIVITIES[stage]):
            for person in people:
                # P5/6 monitor and feedback use disjoint windows.
                offset = 4 if part == 2 else 0
                for t in range(n // len(people)):
                    segment = segments[offset + t]
                    path = f'data/a{activity:02}/p{person}/s{segment:02}.txt'
                    signal = np.loadtxt(io.BytesIO(archive.read(path)), delimiter=',',
                                        usecols=range(start, start + 6))
                    require(signal.shape == (125, 6) and np.isfinite(signal).all(), 'bad sensor')
                    signals.append(signal.T)
                    log.append(['motion', channel, part, k, path])
        parts.append((vector(signals), np.repeat(np.arange(6), n)))
    return parts


def _shuffle_train(pair, stage, channel):
    x, y = pair
    rng = np.random.default_rng(11000 + stage * 10 + channel)
    seq = [rng.permutation(np.flatnonzero(y == k)) for k in range(6)]
    first = np.concatenate([ids[:16] for ids in seq])
    rest = np.concatenate([ids[16:] for ids in seq])
    order = np.concatenate((rng.permutation(first), rng.permutation(rest)))
    return x[order], y[order]


def material(stage):
    """Return train, monitor, feedback, test, and provenance manifest for stage 0 or 1."""
    require(stage in (0, 1), 'invalid stage')
    archives = {k: v for k, v in FILES.items() if k.endswith('.gz')}
    archives['activities.zip'] = HASH
    for path, digest in archives.items():
        with open(path, 'rb') as f:
            require(hashlib.file_digest(f, 'sha256').hexdigest() == digest, 'archive drift ' + path)
    log = []
    pics = _pictures(stage, log)
    with zipfile.ZipFile('activities.zip') as archive:
        arm = _motion(archive, stage, 0, log)
        leg = _motion(archive, stage, 1, log)
    require(len({r[-1] for r in log}) == len(log), 'duplicate evidence')
    channels = [pics, arm, leg]
    splits = [list(items) for items in zip(*channels)]
    splits[0] = [_shuffle_train(pair, stage, c) for c, pair in enumerate(splits[0])]
    manifest = {
        'stage': stage, 'first_columns': list(COLUMNS[stage]),
        'digest': hashlib.sha256(json.dumps(log, separators=(',', ':')).encode()).hexdigest(),
        'image_classes': list(IMAGE_CLASSES[stage]),
        'activity_classes': list(ACTIVITIES[stage]),
        'subjects': [list(p) for p in PEOPLE],
        'counts_per_class': list(COUNTS),
        'archive_sha256': archives,
        'image_sha256': [r[-1] for r in log if r[0] == 'image'],
        'overlap_notes': ('Only segments 21-24 of the left leg coincide with AM right-arm '
                          'windows for training and test. Different sensors.' if stage == 0 else
                          'New activities. All images distinct from AL, AM and stage 0.'),
        'segments': [list(s) for s in SEGMENTS[stage]],
    }
    return (*splits, manifest)
