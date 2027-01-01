"""Learn from earlier disagreements without giving an exam a teaching channel."""
import numpy as np


def _pair(a, b):
    i = np.arange(len(a))
    left, right = a.argmax(1), b.argmax(1)
    u = a[i,left] - a[i,right]
    v = b[i,right] - b[i,left]
    group = np.select((u>2*v, u>v, v>2*u, v>u), (0,1,4,3), default=2)
    return left, right, group


class Guard:
    """One instance per independent local stream with its own source revision.

    Feedback is paired, including the unselected head. No future inputs or
    exam labels are required by predict. Only teach commits a new lesson.
    """

    def __init__(self, start):
        self._start = self._weights(start).copy()
        self._start.setflags(write=False)
        self._counts = {name:[[0,0] for _ in range(5)] for name in ('keep','take')}
        self._lesson = 0

    @staticmethod
    def _weights(w):
        if (type(w) is not np.ndarray or w.dtype.kind!='i' or w.ndim!=2
                or len(w)<2 or not w.size or w.min() < -32768 or w.max()>32768):
            raise ValueError('invalid JO head')
        return w.astype(np.int64,copy=False)

    def _scores(self, questions, own, latest):
        a,b = self._weights(own),self._weights(latest)
        if (a.shape!=self._start.shape or b.shape!=a.shape or
                type(questions) is not np.ndarray or questions.dtype.kind!='i'
                or questions.ndim!=2 or questions.shape[1]!=a.shape[1]
                or not questions.size or questions.min()<0 or questions.max()>1024
                or not questions.any(axis=1).all()):
            raise ValueError('incompatible question or head')
        if a.shape[1]*1024*32768*4 >= 2**63:
            raise ArithmeticError('integer margin overflow')
        return tuple(questions @ w.T for w in (a,self._start,b))

    def predict(self, questions, own, latest):
        a,start,donor = self._scores(questions,own,latest)
        out = dict(own=a.argmax(1), start=start.argmax(1), latest=donor.argmax(1),
                   mean=(a+start).argmax(1))
        for name,other in (('keep',start),('take',donor)):
            first,second,group = _pair(a,other)
            out[name+'Margin'] = np.where(group>2,second,first)
            for price,key in ((1,'Learn'),(4,'Safe')):
                evidence = [r-price*h for r,h in self._counts[name]]
                total = sum(evidence)
                if price==1:
                    out[name+'Global'] = (second if total>0 else first).copy()
                use = np.array([3*s+total>0 or (3*s+total==0 and i>2)
                                for i,s in enumerate(evidence)])
                out[name+key] = np.where(use[group],second,first)
        out['joint'] = np.where(out['takeLearn']!=out['own'],out['takeLearn'],out['keepLearn'])
        return out

    def teach(self, lesson, questions, own, latest, labels):
        """Recompute the original contrasts before updating the learner's weights."""
        if type(lesson) is not int or lesson!=self._lesson:
            raise ValueError('out-of-order feedback')
        a,start,donor = self._scores(questions,own,latest)
        if (type(labels) is not np.ndarray or labels.shape!=(len(a),)
                or labels.dtype.kind!='i' or labels.min()<0 or labels.max()>=a.shape[1]):
            raise ValueError('invalid feedback')
        updates = {}
        for name,other in (('keep',start),('take',donor)):
            first,second,group = _pair(a,other)
            r = np.bincount(group[(first!=labels)&(second==labels)],minlength=5)
            h = np.bincount(group[(first==labels)&(second!=labels)],minlength=5)
            updates[name] = [[x+int(r[i]),y+int(h[i])]
                             for i,(x,y) in enumerate(self._counts[name])]
        self._counts = updates
        self._lesson += 1
