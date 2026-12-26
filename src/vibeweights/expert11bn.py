"""One local voice expert. Keep the old readout intact and share the input layer."""
from hashlib import sha256
import numpy as np
if __package__:
    from . import crossmodal11bm as cm
    from .sensor11bm import Sensor
else:
    import crossmodal11bm as cm
    from sensor11bm import Sensor


def boundary(new,reserve):
    matrices=[]
    for group in (new,reserve):
        x=np.asarray(group)
        if (x.ndim!=2 or x.shape[1]!=480 or not len(x) or x.dtype.kind not in 'iuf'
                or not np.isfinite(x).all()):
            raise ValueError('invalid acoustic experiences')
        matrices.append(x.astype(float))
    a,b=matrices
    with np.errstate(over='raise',invalid='raise'):
        midpoint=(a.mean(0)+b.mean(0))/2
        a,b=a-midpoint,b-midpoint
        gram=(a.T@a/len(a)+b.T@b/len(b))/2
        ridge=np.trace(gram)/len(gram)
        if ridge==0:
            return np.zeros(481,dtype=np.float32)
        normal=np.linalg.solve(gram+ridge*np.eye(len(gram)),(a.mean(0)-b.mean(0))/2)
        return np.r_[normal,-midpoint@normal].astype(np.float32)


class Specialist:
    def __init__(self,base,trained,gate):
        if (not all(a is b for a,b in zip(base.weights[:2],trained.weights[:2]))
                or gate.shape!=(481,) or gate.dtype!=np.float32 or not np.isfinite(gate).all()
                or any(x.dtype!=np.float32 or x.shape!=y.shape or not np.isfinite(x).all()
                       for x,y in zip(trained.weights[2:],base.weights[2:]))):
            raise ValueError('incompatible expert')
        self.base=base
        self.expert=trained
        self.gate=gate.copy()
        self.gate.flags.writeable=False

    def choose(self,x):
        x=np.asarray(x)
        if (x.ndim!=2 or x.shape[1]!=480 or x.dtype.kind not in 'iuf' or not np.isfinite(x).all()):
            raise ValueError('invalid features')
        with np.errstate(over='raise',invalid='raise'):
            # Fixed per-row summation, independent of order or the rest of the batch.
            return (np.einsum('ij,j->i',x.astype(float),self.gate[:-1])+self.gate[-1])>0

    def scores(self,x):
        choice=self.choose(x)
        p=self.base.scores(x)
        if choice.any():
            p[choice]=self.expert.scores(x)[choice]
        return p

    def encode(self):
        body=b'VWE1'+cm.encode(self.base)
        body+=b''.join(x.astype('<f4').tobytes() for x in (*self.expert.weights[2:],self.gate))
        return body+sha256(body).digest()

    @classmethod
    def decode(cls,data):
        if (type(data) is not bytes or len(data)!=28316 or data[:4]!=b'VWE1'
                or sha256(data[:-32]).digest()!=data[-32:]):
            raise ValueError('bad voice expert')
        base=cm.decode(data[4:23120])
        values=np.frombuffer(data,dtype='<f4',count=1291,offset=23120)
        head,bias,gate=np.split(values,[800,810])
        return cls(base,Sensor((*base.weights[:2],head.reshape(80,10),bias)),gate)
