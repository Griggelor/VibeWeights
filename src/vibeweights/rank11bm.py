"""Learn an abstaining comparison rule, with no word-specific parameters."""
from difflib import SequenceMatcher
from hashlib import sha256
import numpy as np

if __package__:
    from .dictionary11bm import score, normalize
else:
    from dictionary11bm import score, normalize


WIDTH = 9


def competition(x):
    """Margin over the best other entry, not over the entry itself."""
    second, best = np.sort(x, axis=1)[:, -2:].T
    return x - np.where(x == best[:, None], second[:, None], best[:, None])


def features(table, lang):
    """Index order is canonical. Last column stands for 'no anchor'."""
    if type(lang) is not str or len(lang)!=2 or lang=='de':
        raise ValueError('foreign language required')
    source = sorted(k for k in table.vectors if k.startswith(lang))
    names = sorted(k for k in table.vectors if k.startswith('de'))
    if min(len(names),len(source))<2:
        raise ValueError('insufficient alternatives')
    q,a = table.matrix(source),table.matrix(names)
    sim = score(a,q)
    centered = normalize(q-q.mean(axis=0)) @ normalize(a-a.mean(axis=0)).T
    spelling = np.array([[SequenceMatcher(None,w[2:].casefold(),v[2:].casefold()).ratio()
                          for v in names] for w in source])
    feats = np.stack((sim,competition(sim),competition(sim.T).T,centered,
                      competition(centered),competition(centered.T).T,
                      spelling,competition(spelling),np.ones_like(sim)),axis=-1)
    return source, names+[None], np.pad(feats,((0,0),(0,1),(0,0)))


def probabilities(x,weights):
    s = x @ weights
    p = np.exp(s-s.max(axis=1,keepdims=True))
    return p/p.sum(axis=1,keepdims=True)


def fit(x,y,prior=None):
    """Deterministic ridge-regularized multinomial logistic regression."""
    if (x.ndim!=3 or not len(x) or x.shape[2]!=WIDTH or not np.isfinite(x).all()
            or y.shape!=(len(x),) or y.dtype.kind not in 'iu' or (y<0).any()
            or (y>=x.shape[1]).any()):
        raise ValueError('one valid decision per observation required')
    start = np.zeros(WIDTH) if prior is None else prior.copy()
    if start.shape!=(WIDTH,) or not np.isfinite(start).all():
        raise ValueError('invalid prior')
    # Newton step with positive ridge. Refit from the same inherited rule on revision.
    w = start.astype(float)
    reg = .04
    def objective(t):
        s = x @ t
        return float((np.logaddexp.reduce(s,axis=1)-s[np.arange(len(y)),y]).sum()
                     + reg/2*((t-start)**2).sum())
    for _ in range(32):
        p = probabilities(x,w)
        mu = np.einsum('ij,ijk->ik',p,x)
        grad = (mu-x[np.arange(len(y)),y]).sum(axis=0)+reg*(w-start)
        if np.max(abs(grad))<1.e-9:
            break
        delta = (x-mu[:,None,:])*np.sqrt(p[:,:,None])
        d = delta.reshape(-1,WIDTH)
        step = np.linalg.solve(d.T@d+reg*np.eye(WIDTH),grad)
        loss = objective(w)
        for k in range(24):
            trial = w-step*2.**-k
            if objective(trial)<=loss:
                w = trial
                break
        else:
            break
    return w


def pack(weights):
    if weights.shape!=(WIDTH,) or not np.isfinite(weights).all() or np.max(abs(weights))>1.e6:
        raise ValueError('invalid rank weights')
    body = b'VWR1'+weights.astype('<f8').tobytes()
    return body+sha256(body).digest()


def unpack(blob):
    if (type(blob) is not bytes or len(blob)!=36+8*WIDTH or blob[:4]!=b'VWR1'
            or sha256(blob[:-32]).digest()!=blob[-32:]):
        raise ValueError('invalid rank file')
    w = np.frombuffer(blob,'<f8',WIDTH,4)
    if pack(w)!=blob:
        raise ValueError('invalid rule')
    return w


class Reader:
    def __init__(self,table,rule,languages=('en','fr','it')):
        self.prior = unpack(rule)
        self.weights = self.prior
        self.examples = {}
        self.revision = 0
        self.rows = {}
        for lang in languages:
            keys, self.names, data = features(table,lang)
            for key, row in zip(keys,data,strict=True):
                self.rows[key] = row
        if not self.rows:
            raise ValueError('empty reader')

    def read(self,key):
        if key not in self.rows:
            return dict(action='unknown',candidate=None)
        p = probabilities(self.rows[key][None],self.weights)[0]
        margin = np.sort(p)[-2:]
        name = self.names[int(p.argmax())]
        return dict(action='ask' if name is None else 'review',candidate=name,
                    margin=float(margin[1]-margin[0]))

    def revise(self,changes,revision,*,forget=()):
        """None is a confirmed gap. Removal of a lesson is a separate operation."""
        if (type(revision) is not int or revision!=self.revision or type(changes) is not dict
                or set(changes).intersection(forget)):
            raise ValueError('stale or conflicting revision')
        new = self.examples.copy()
        for key in forget:
            if key not in new:
                raise ValueError('missing lesson')
            del new[key]
        for key,name in changes.items():
            if key not in self.rows or name not in self.names:
                raise ValueError('invalid lesson')
            new[key] = name
        keys = sorted(new)
        trained = (fit(np.stack([self.rows[k] for k in keys]),
                       np.array([self.names.index(new[k]) for k in keys]),self.prior)
                   if keys else self.prior)
        self.examples,self.weights = new,trained
        self.revision += 1
