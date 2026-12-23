"""Fresh pictures and disjoint participants. No stored raw media or vital-sign data."""
import gzip
import hashlib
import io
import json
import zipfile
import numpy as np
from vibeweights.course11ai import pack, require

FILES = {
    'motion.zip': '16ad0ce709f3f00df18f348610d15bce0884b79e2143f57f446493673f02b8e0',
    't10k-images-idx3.gz': '346e55b948d973a97e58d2351dde16a484bd415d4595297633bb08f03db6a073',
    't10k-labels-idx1.gz': '67da17c76eaffca5446c3361aaab5c3cd6d1c2608764d35dfb1850b086bf8dd5',
    'train-images-idx3.gz': '3aede38d61863908ad78613f6a32ed271626dd12800ba2636569512369268a84',
    'train-labels-idx1.gz': 'a04f17134ac03560a47e3764e11b92fc97de4d1bfaf8ba1a3aa29af54cc90845'}
COUNTS = (64, 24, 32)
PEOPLE = (((1,2,3), (7,), (9,)), ((4,5,6), (8,), (10,)))


def images(log):
    result, seen = [], set()
    for part, n in enumerate(COUNTS):
        split = 't10k' if part == 2 else 'train'
        with gzip.open(split+'-images-idx3.gz') as f:
            pixels = np.frombuffer(f.read(), np.uint8, offset=16).reshape(-1,28,28)
        with gzip.open(split+'-labels-idx1.gz') as f:
            labels = np.frombuffer(f.read(), np.uint8, offset=8)
        out = []
        for k, label in enumerate((0,1,2,5,7,9)):
            count = 0
            for index in np.flatnonzero(labels == label):
                p = pixels[index]
                digest = hashlib.sha256(p.tobytes()).hexdigest()
                if digest in seen:
                    continue
                seen.add(digest)
                log.append([part, int(index), k, digest])
                out.append(p.reshape(14,2,14,2).mean((1,3)).ravel())
                count += 1
                if count == n:
                    break
            require(count == n, 'picture count')
        result.append((pack(out), np.repeat(np.arange(6), n)))
    return result


def vector(signals):
    v = np.asarray(signals, float)
    fft = np.log1p(abs(np.fft.rfft(v, axis=2)))
    return pack(np.column_stack([v.mean(2), v.std(2), np.diff(v,axis=2).std(2),
                                 v.min(2), v.max(2), fft.reshape(len(v),-1),
                                 v.reshape(len(v),3,8,8).mean(3).reshape(len(v),-1)]))


def windows(values, label, start):
    rows = []
    for i in range(0, len(values)-63, 64):
        if (values[i:i+64, -1] == label).all():
            rows.append((i, values[i:i+64, start:start+3].T))
    return rows


def material():
    for path, digest in FILES.items():
        with open(path, 'rb') as f:
            require(hashlib.file_digest(f, 'sha256').hexdigest() == digest, 'media drift '+path)
    log, sources = [], []
    channels = [images(log)]
    with zipfile.ZipFile('motion.zip') as archive:
        for c, groups in enumerate(PEOPLE):
            subject = []
            for part, (people, n) in enumerate(zip(groups, COUNTS)):
                data = {}
                for person in people:
                    raw = archive.read(f'MHEALTHDATASET/mHealth_subject{person}.log')
                    data[person] = np.loadtxt(io.BytesIO(raw), usecols=(0,1,2,5,6,7,23))
                out = []
                for k, label in enumerate((1,2,3,4,9,10)):
                    pool = [(p,i,x) for p in people for i,x in windows(data[p], label, 3*c)]
                    require(len(pool) >= n, f'not enough windows {people}, {label}, {len(pool)}')
                    for j in np.linspace(0,len(pool)-1,n,dtype=int):
                        person, i, x = pool[j]
                        log.append([c, part, person, i, k])
                        out.append(x)
                        if c == part == 0:
                            sources.append((person,k))
                subject.append((vector(out), np.repeat(np.arange(6), n)))
            channels.append(subject)
    train, cal, test = map(list, zip(*channels))
    monitor, lesson = [], []
    for x,y in cal:
        mask = np.arange(len(y)) % 24 < 8
        monitor.append((x[mask],y[mask]))
        lesson.append((x[~mask],y[~mask]))
    require(all(np.isfinite(x).all() for d in (train,cal,test) for x,_ in d), 'bad signal')
    return train, monitor, lesson, test, sources, hashlib.sha256(json.dumps(log).encode()).hexdigest()
