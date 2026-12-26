"""Grow, select and remove acoustic specialists without rewriting the donor."""
from hashlib import sha256
import numpy as np
if __package__:
    from . import crossmodal11bm as cm
    from .expert11bn import Specialist,boundary
    from .sensor11bm import Sensor
else:
    import crossmodal11bm as cm
    from expert11bn import Specialist,boundary
    from sensor11bm import Sensor

ROOT_BYTES=23116
HEAD_BYTES=5164


class Population:
    def __init__(self,ear):
        # Detach from external arrays. The canonical base is always recoverable.
        self._root=cm.encode(ear)
        self.base=cm.decode(self._root)
        self._heads={}

    @property
    def keys(self):
        return tuple(sorted(self._heads))

    @staticmethod
    def _values(head):
        return b''.join(v.astype('<f4').tobytes() for v in (*head.expert.weights[2:],head.gate))

    def _insert(self,raw):
        key=sha256(self._root+raw).hexdigest()
        if key in self._heads or len(raw)!=HEAD_BYTES:
            raise ValueError('duplicate or malformed expert')
        w,b,g=np.split(np.frombuffer(raw,'<f4'),[800,810])
        trained=Sensor((*self.base.weights[:2],w.reshape(80,10),b))
        self._heads[key]=Specialist(self.base,trained,g)
        return key

    def add(self,expert):
        if cm.encode(expert.base)!=self._root:
            raise ValueError('different base')
        return self._insert(self._values(expert))

    def forget(self,key):
        if key not in self._heads:
            raise ValueError('unknown specialist')
        del self._heads[key]

    def predict(self,x):
        x=np.asarray(x)
        if x.ndim!=2 or x.shape[1]!=480 or x.dtype.kind not in 'iuf' or not np.isfinite(x).all():
            raise ValueError('invalid acoustic input')
        best=np.zeros(len(x))
        ids=np.zeros(len(x),dtype=int)
        names=(None,*self.keys)
        with np.errstate(over='raise',invalid='raise'):
            acoustic=x.astype(float)
            for i,key in enumerate(names[1:],1):
                g=self._heads[key].gate
                z=np.einsum('ij,j->i',acoustic,g[:-1])+g[-1]
                accept=z>best
                best[accept]=z[accept]
                ids[accept]=i
            a,b=self.base.weights[:2]
            hidden=np.tanh(x.astype(np.float32)@a+b)
            out=np.empty((len(x),10),dtype=np.float32)
            for i in np.unique(ids):
                member=self.base if i==0 else self._heads[names[i]].expert
                w,d=member.weights[2:]
                selected=ids==i
                logits=hidden[selected]@w+d
                p=np.exp(logits-logits.max(axis=1,keepdims=True))
                out[selected]=p/p.sum(axis=1,keepdims=True)
        return out,tuple(names[i] for i in ids)

    def encode(self):
        body=b'VWP2'+self._root+b''.join(self._values(self._heads[k]) for k in self.keys)
        return body+sha256(body).digest()

    @classmethod
    def decode(cls,data):
        n=4+ROOT_BYTES
        if (type(data) is not bytes or len(data)<n+32 or (len(data)-n-32)%HEAD_BYTES
                or data[:4]!=b'VWP2' or sha256(data[:-32]).digest()!=data[-32:]):
            raise ValueError('bad population file')
        obj=cls(cm.decode(data[4:n]))
        for i in range(n,len(data)-32,HEAD_BYTES):
            obj._insert(data[i:i+HEAD_BYTES])
        if obj.encode()!=data:
            raise ValueError('noncanonical population')
        return obj

    def propose(self,eyes,audio,images,reserve,ask,*,budget=12,admission="legacy"):
        """Generate a candidate in isolation. Adoption is a separate call to add()."""
        if not __package__:
            raise RuntimeError('training requires the source modules')
        from .inquiry11bn import inquire
        if audio.shape!=(300,480) or images.shape!=(300,196) or reserve.shape!=(250,480):
            raise ValueError('unexpected training material')
        if admission not in ('legacy','small','solo','group'):
            raise ValueError('unknown admission policy')
        gate=(boundary(audio,reserve) if admission=='legacy'
              else boundary(audio[:200],reserve[:200]))
        votes,asked=inquire(eyes.scores(images),self.base.scores(audio),ask,budget=budget)
        if votes is None:
            return None,asked,None
        if admission in ('solo','group'):
            group=Population(self.base) if admission=='solo' else self
            return group._admit(gate,audio,votes,reserve[200:]),asked,votes
        model,step=adapt(self.base,audio,votes,reserve)
        return (Specialist(self.base,model,gate) if step else None),asked,votes


    def _admit(self,gate,audio,votes,check):
        from .voices11bm import fraction
        train=votes[:200]
        model,info=cm._fit(self.base,audio[:200],train.argmax(1),train.max(1)>=.95,True)
        valid=votes[200:].max(1)>=.95
        if info['blocked'] or valid.sum()<50:
            return None
        target=votes[200:][valid].argmax(1)
        test=np.vstack((check,audio[200:][valid]))
        before=self.predict(test)[0].argmax(1)
        baseline=int((before[len(check):]==target).sum())
        if 5*baseline<3*len(target):
            return None
        best=None
        high=baseline+1
        for quarters in range(1,5):
            expert=Specialist(self.base,fraction(self.base,model,quarters),gate)
            trial=Population.decode(self.encode())
            if sha256(self._root+self._values(expert)).hexdigest() in self._heads:
                continue
            trial.add(expert)
            pred=trial.predict(test)[0].argmax(1)
            agree=int((pred[len(check):]==target).sum())
            if np.array_equal(before[:len(check)],pred[:len(check)]) and agree>high:
                high=agree
                best=expert
        return best


def adapt(ear,audio,votes,reserve):
    from .voices11bm import choose
    train=votes[:200]
    model,_=cm._fit(ear,audio[:200],train.argmax(1),train.max(1)>=.95,True)
    result,info=choose(ear,model,reserve,audio[200:],votes[200:])
    return result,info['quarters']
