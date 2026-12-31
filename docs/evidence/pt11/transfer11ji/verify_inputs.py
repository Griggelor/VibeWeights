"""Decode the pinned archives independently using integer area averaging."""
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np

KEYS = {
    "fashion": [
        "346e55b948d973a97e58d2351dde16a484bd415d4595297633bb08f03db6a073",
        "67da17c76eaffca5446c3361aaab5c3cd6d1c2608764d35dfb1850b086bf8dd5",
        "3aede38d61863908ad78613f6a32ed271626dd12800ba2636569512369268a84",
        "a04f17134ac03560a47e3764e11b92fc97de4d1bfaf8ba1a3aa29af54cc90845"
    ],
    "kmnist": [
        "edd7a857845ad6bb1d0ba43fe7e794d164fe2dce499a1694695a792adfac43c5",
        "20bb9a0ef54c7db3efc55a92eef5582c109615df22683c380526788f98e42a1c",
        "51467d22d8cc72929e2a028a0428f2086b092bb31cfb79c69cc0a90ce135fde4",
        "e38f9ebcd0f3ebcdec7fc8eabdcdaef93bb0df8ea12bee65224341c8183d8e17"
    ]
}
CUTS = dict(ji=(0,200), jj=(200,400), jm=(400,550), jn=(550,700), jr=(700,800))


def read(folder):
    raw = [(Path(folder)/f'{stem}-{kind}-ubyte.gz').read_bytes() for stem in ('t10k','train')
           for kind in ('images-idx3','labels-idx1')]
    hashes = [sha256(data).hexdigest() for data in raw]
    if hashes not in KEYS.values():
        raise ValueError('unrecognized input')
    name = next(k for k in KEYS if KEYS[k]==hashes)
    used = {bytes(196)}
    def recover(pair, count):
        images, labels = map(gzip.decompress,pair)
        if (np.frombuffer(images[:16],'>u4').tolist()!=[2051,count,28,28] or
                np.frombuffer(labels[:8],'>u4').tolist()!=[2049,count]):
            raise ValueError('bad dimensions')
        a = np.frombuffer(images[16:],dtype='u1').reshape(count,28,28).astype(np.int16)
        total = sum(a[:,i::2,j::2] for i in [0,1] for j in [0,1])
        q, r = np.divmod(total,4)
        matrix = (q + ((r>2)|((r==2)&(q%2==1)))).reshape(count,196).astype('u1')
        lookup = {}
        for i,row in enumerate(matrix):
            lookup.setdefault(bytes(row),i)
        keep = [i for key,i in lookup.items() if key not in used]
        used.update(lookup)
        return matrix[keep], np.frombuffer(labels[8:],dtype='u1').reshape(count)[keep]
    return name, *recover(raw[2:],60000), *recover(raw[:2],10000)


def extract(raw, code):
    name,x,y,test,truth = raw
    left,right = CUTS[code]
    seen = [0]*10
    indices = []
    for i,k in enumerate(truth):
        if left <= seen[k] < right:
            indices.append(i)
        seen[k] += 1
    if min(seen)<900 or min(np.bincount(y,minlength=10))<5000:
        raise ValueError('missing images')
    return name, *(a.astype('i8') for a in (x,y,test[indices],truth[indices]))


def load(path, code):
    return extract(read(path),code)


def check(folder, record):
    raw = read(folder)
    def summary(data):
        return [[a.shape[0],sha256(bytes(a.astype('u1'))).hexdigest()] for a in data]
    expected = dict(train=summary(raw[1:3]), dataset=raw[0],usable=len(raw[-1]))
    for key in CUTS:
        expected[key] = summary(extract(raw,key)[3:])
    if record != json.dumps(expected,sort_keys=True)+'\n':
        raise ValueError('panel mismatch')
    print('Independent input check OK',expected['dataset'],expected['usable'])


if __name__=='__main__':
    check(sys.argv[1],Path(sys.argv[2]).read_text(encoding='utf-8'))
