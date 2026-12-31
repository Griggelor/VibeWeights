"""Portable integer intent classifier. The only input besides its rows is a feature batch."""
from hashlib import sha256
from pathlib import Path
import struct
import sys

import numpy as np


def pack(weights):
    if (type(weights) is not np.ndarray or weights.ndim!=2 or weights.dtype.kind!='i'
            or min(weights.shape)<1 or int(weights.max())>=2**31 or int(weights.min())< -2**31):
        raise ValueError('invalid intent weights')
    return struct.pack('<4sII',b'JO01',*weights.shape)+weights.astype('<i4').tobytes()


def unpack(packet,expected):
    if type(packet) is not bytes or len(packet)<12 or sha256(packet).hexdigest()!=expected:
        raise ValueError('wrong intent package')
    tag,n,d = struct.unpack_from('<4sII',packet)
    if tag!=b'JO01' or min(n,d)<1 or 12+4*n*d!=len(packet):
        raise ValueError('incomplete intent package')
    return np.frombuffer(packet,dtype='<i4',offset=12).reshape(n,d)


def predict(x,w):
    if (type(x) is not np.ndarray or type(w) is not np.ndarray or x.ndim!=2 or w.ndim!=2
            or not x.size or not w.size or x.shape[1]!=w.shape[1]
            or x.dtype.kind not in 'iu' or w.dtype.kind!='i'):
        raise ValueError('invalid batch')
    def bound(m):
        return max(abs(int(m.min())),abs(int(m.max())))
    if bound(x)*bound(w)*x.shape[1]>=2**53:
        raise ArithmeticError('integer precision')
    # Every partial sum is an exactly representable integer under this bound.
    scores = x.astype(np.float64) @ w.astype(np.float64).T
    return scores.argmax(axis=1),int(((scores==scores.max(axis=1,keepdims=True)).sum(axis=1)>1).sum())


if __name__=='__main__':
    matrix = np.load('examples.npy',allow_pickle=False)
    for i,stamp in enumerate(sys.argv[1:]):
        model = unpack(Path(str(i)).read_bytes(),stamp)
        answer,_ = predict(matrix,model)
        sys.stdout.buffer.write(answer.astype('<i4').tobytes())
    if any(name.startswith('vibeweights') for name in sys.modules):
        raise ValueError('learner imported')
