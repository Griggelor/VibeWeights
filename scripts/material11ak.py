"""Pinned media, subject-disjoint inertial signals and a deterministic source manifest."""
import hashlib
import io
import json
import tarfile
import zipfile
import numpy as np
from vibeweights.course11ai import pack, require

PHOTOS = 'c4a38c50a1bc5f3a1c5537f2155ab9d68f9f25eb1ed8d9ddda3db29a59bca1dd'
SENSORS = 'c00b803081a5c797cd5e4b83700a9810b38d53d9d84e01917e090e1fdbc81031'
COUNTS = (64, 24, 32)


def pictures(path, weights, log):
    from PIL import Image
    from photo11ag import encoder
    net = encoder(weights)
    seen = set()
    result = []
    with tarfile.open(path) as archive:
        def batch(name):
            raw = archive.extractfile('cifar-10-batches-bin/'+name+'.bin').read()
            return np.frombuffer(raw, np.uint8).reshape(-1, 3073)
        data = batch('data_batch_1')
        for part, count in enumerate(COUNTS):
            if part == 2:
                data = batch('test_batch')
            images, labels = [], []
            for k, category in enumerate((0, 1, 2, 3, 4, 8)):
                for i in np.flatnonzero(data[:, 0] == category):
                    raw = data[i, 1:]
                    key = hashlib.sha256(raw.tobytes()).hexdigest()
                    if key in seen:
                        continue
                    seen.add(key)
                    images.append(Image.fromarray(raw.reshape(3, 32, 32).transpose(1, 2, 0)))
                    labels.append(k)
                    log.append([part, int(i), k, key])
                    if labels.count(k) == count:
                        break
                require(labels.count(k) == count, 'insufficient pictures')
            result.append((pack(net(images)), np.array(labels)))
    return result


def vector(signals):
    # No normalisation using other people or future splits.
    values = np.asarray(signals, float)
    fft = abs(np.fft.rfft(values, axis=-1)) / 128
    jerk = np.diff(values, axis=-1)
    return pack(np.column_stack([values.mean(2), values.std(2), jerk.std(2),
                                 values.min(2), values.max(2),
                                 values.reshape(len(values), 3, 8, 16).mean(3).reshape(len(values), -1),
                                 np.log1p(100*fft).reshape(len(values), -1)]))


def sensors(path, log):
    with zipfile.ZipFile(path) as outer:
        inner = outer.read('UCI HAR Dataset.zip')
    result = [[], []]
    people, sources = [], []
    with zipfile.ZipFile(io.BytesIO(inner)) as archive:
        for split in ('train', 'test'):
            def read(name, dtype=int):
                key = f'UCI HAR Dataset/{split}/{name}_{split}.txt'
                return np.loadtxt(io.BytesIO(archive.read(key)), dtype=dtype)
            person, label = read('subject'), read('y')-1
            ids = np.unique(person)
            cuts = [8, 16, 18] if split == 'train' else [4]
            blocks = np.split(ids, cuts)
            for c, channel in enumerate(('total_acc', 'body_gyro')):
                signals = np.stack([read('Inertial Signals/'+channel+'_'+a, float) for a in 'xyz'], axis=1)
                for pos in range(c, len(blocks), 2):
                    group = blocks[pos]
                    part = pos//2 if split == 'train' else 2
                    people.append(group.tolist())
                    take = []
                    for k in range(6):
                        # Spread each label over people and time. No adjacent train/test overlap.
                        pool = np.flatnonzero((label == k) & np.isin(person, group))
                        n = COUNTS[part]
                        require(len(pool) >= n, 'insufficient inertial evidence')
                        take.extend(pool[np.linspace(0, len(pool)-1, n, dtype=int)])
                    for i in take:
                        log.append([channel, part, int(i), int(person[i]), int(label[i])])
                        if c == 0 and part == 0:
                            sources.append((int(person[i]), int(label[i])))
                    result[c].append((vector(signals[take]), label[take]))
    flat = sum(people, [])
    require(len(flat) == len(set(flat)) == 30, 'overlapping people')
    return result, sources, people


def material(archive, signals, weights):
    for path, digest in [(archive, PHOTOS), (signals, SENSORS)]:
        with open(path, 'rb') as f:
            require(hashlib.file_digest(f, 'sha256').hexdigest() == digest, 'media drift')
    log = []
    channels, sources, people = sensors(signals, log)
    all_data = [pictures(archive, weights, log), *channels]
    train, calibration, test = map(list, zip(*all_data))
    monitor, lesson = [], []
    for x, y in calibration:
        mask = np.arange(len(y)) % 24 < 8
        monitor.append((x[mask], y[mask]))
        lesson.append((x[~mask], y[~mask]))
    manifest = hashlib.sha256(json.dumps(log).encode()).hexdigest()
    return train, monitor, lesson, test, sources, manifest, people
