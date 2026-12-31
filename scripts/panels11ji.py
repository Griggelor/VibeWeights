"""Reproducible, mutually exclusive transfer panels. No dataset is packaged."""
import gzip
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys
import urllib.request

import numpy as np

FILES = {
    "fashion": {
        "t10k-images-idx3-ubyte.gz": [
            4422102,
            "346e55b948d973a97e58d2351dde16a484bd415d4595297633bb08f03db6a073"
        ],
        "t10k-labels-idx1-ubyte.gz": [
            5148,
            "67da17c76eaffca5446c3361aaab5c3cd6d1c2608764d35dfb1850b086bf8dd5"
        ],
        "train-images-idx3-ubyte.gz": [
            26421880,
            "3aede38d61863908ad78613f6a32ed271626dd12800ba2636569512369268a84"
        ],
        "train-labels-idx1-ubyte.gz": [
            29515,
            "a04f17134ac03560a47e3764e11b92fc97de4d1bfaf8ba1a3aa29af54cc90845"
        ]
    },
    "kmnist": {
        "t10k-images-idx3-ubyte.gz": [
            3041136,
            "edd7a857845ad6bb1d0ba43fe7e794d164fe2dce499a1694695a792adfac43c5"
        ],
        "t10k-labels-idx1-ubyte.gz": [
            5120,
            "20bb9a0ef54c7db3efc55a92eef5582c109615df22683c380526788f98e42a1c"
        ],
        "train-images-idx3-ubyte.gz": [
            18165135,
            "51467d22d8cc72929e2a028a0428f2086b092bb31cfb79c69cc0a90ce135fde4"
        ],
        "train-labels-idx1-ubyte.gz": [
            29497,
            "e38f9ebcd0f3ebcdec7fc8eabdcdaef93bb0df8ea12bee65224341c8183d8e17"
        ]
    }
}
BASE = {
    'fashion': ('https://raw.githubusercontent.com/zalandoresearch/fashion-mnist/b2617bb6d3ffa2e429640350f613e3291e10b141/data/fashion/',
                'https://fashion-mnist.s3.eu-central-1.amazonaws.com/',
                'https://storage.googleapis.com/tensorflow/tf-keras-datasets/'),
    'kmnist': ('https://codh.rois.ac.jp/kmnist/dataset/kmnist/',
               'http://codh.rois.ac.jp/kmnist/dataset/kmnist/'),
}
WINDOW = {'ji': (0, 200), 'jj': (200, 400), 'jm': (400, 550), 'jn': (550, 700), 'jr': (700,800)}


def acquire(name, folder):
    folder = Path(folder)
    folder.mkdir(exist_ok=True, parents=True)
    for filename, (size, expected) in FILES[name].items():
        target = folder / filename
        if target.exists():
            if sha256(target.read_bytes()).hexdigest() != expected:
                raise ValueError(f'wrong input already present: {filename}')
            continue
        for base in BASE[name] * 2:
            try:
                with urllib.request.urlopen(base+filename, timeout=30) as reply:
                    payload = reply.read(size+1)
                if len(payload) == size and sha256(payload).hexdigest() == expected:
                    with target.open('xb') as f:
                        f.write(payload)
                    break
            except OSError as exc:
                print(f'{base}{filename} {exc}', file=sys.stderr)
        else:
            raise OSError('could not recover verified '+filename)


def decode(raw, n, image):
    data = gzip.decompress(raw)
    prefix = struct.pack('>IIII', 2051, n, 28, 28) if image else struct.pack('>II', 2049, n)
    if not data.startswith(prefix) or len(data) != len(prefix)+n*(784 if image else 1):
        raise ValueError('bad IDX header or length')
    block = np.frombuffer(data, np.uint8, offset=len(prefix))
    if not image:
        if np.any(block > 9):
            raise ValueError('unrecognized label')
        return block
    return np.rint(block.reshape(n,14,2,14,2).mean((2,4))).astype(np.uint8).reshape(n,196)


def distinct(images, labels, used):
    indices = []
    for i, row in enumerate(images):
        key = row.tobytes()
        if key not in used and row.any():
            used.add(key)
            indices.append(i)
    return images[indices], labels[indices]


def inputs(folder):
    data = {filename:(Path(folder)/filename).read_bytes() for filename in FILES['fashion']}
    signature = {filename:[len(b), sha256(b).hexdigest()] for filename,b in data.items()}
    names = [name for name, expected in FILES.items() if signature == expected]
    if len(names) != 1:
        raise ValueError('unbound input or mixed sources')
    used = set()
    def split(prefix, n):
        def read(image):
            key = 'images-idx3' if image else 'labels-idx1'
            return decode(data[f'{prefix}-{key}-ubyte.gz'],n,image)
        images, labels = distinct(read(True),read(False),used)
        if min(np.bincount(labels,minlength=10)) < (5000 if prefix=='train' else 900):
            raise ValueError('insufficient unique examples')
        return images, labels
    return names[0], *split('train',60000), *split('t10k',10000)


def panel(source, code):
    name, x, y, images, labels = source
    lo, hi = WINDOW[code]
    ids = sorted(i for k in range(10) for i in np.flatnonzero(labels==k)[lo:hi])
    if len(ids) != 10*(hi-lo):
        raise ValueError('incomplete panel')
    return name, x.astype(np.int64), y.astype(np.int64), images[ids].astype(np.int64), labels[ids].astype(np.int64)


def load(path, code):
    return panel(inputs(path),code)


def manifest(source):
    def describe(data):
        return [len(data),sha256(data.astype('u1').tobytes()).hexdigest()]
    record = dict(dataset=source[0],train=list(map(describe,source[1:3])),usable=len(source[4]))
    for key in WINDOW:
        record[key] = list(map(describe,panel(source,key)[3:]))
    return record


if __name__ == '__main__':
    if len(sys.argv)!=3 or sys.argv[1] not in BASE:
        raise SystemExit('usage: panels11ji.py fashion|kmnist directory')
    acquire(*sys.argv[1:])
    print(json.dumps(manifest(inputs(sys.argv[2])),sort_keys=True))
