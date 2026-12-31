"""Learn a full-class readout, then fold it into raw input coordinates."""
from dataclasses import dataclass
import numpy as np
from .fused11gm import Head
from .specialists11gh import UNIT

LIMIT = 2**63-1


def integer_matrix(value):
    if (type(value) is not np.ndarray or value.ndim!=2 or 0 in value.shape or
            value.dtype.kind != 'i' or value.min() <= -2**63):
        raise ValueError('expected nonempty signed matrix within safe magnitude')
    return value.astype(np.int64,copy=False)


def product(a,b):
    a,b=integer_matrix(a),integer_matrix(b)
    if a.shape[1]!=b.shape[0]:
        raise ValueError('incompatible shapes')
    if int(abs(a).max())*max(sum(map(abs,row)) for row in b.T.tolist())>LIMIT:
        raise ArithmeticError('unsafe integer dot product')
    return a@b


def augment(x):
    x=integer_matrix(x)
    return np.column_stack((x,np.ones(len(x),dtype=np.int64)))


def bank(head):
    if type(head) is not Head or set(dict(head.weights))!={str(i) for i in range(len(head.weights))}:
        raise ValueError('expected consecutive output names')
    table=dict(head.weights)
    return integer_matrix(np.asarray([table[str(i)] for i in range(len(table))]))


def head(rows):
    return Head.build({str(i):tuple(r) for i,r in enumerate(integer_matrix(rows).tolist())})


@dataclass(frozen=True,slots=True)
class Layer:
    """Fixed point coefficients. Center by the exact training mean before scoring."""
    factors: Head
    totals: tuple
    count: int

    def __post_init__(self):
        if (type(self.count) is not int or self.count<=0 or type(self.totals) is not tuple
                or len(self.totals)!=bank(self.factors).shape[1]
                or any(type(v) is not int or abs(v)>LIMIT for v in self.totals)):
            raise ValueError('invalid fitted readout')

    def apply(self,z):
        z=integer_matrix(z)
        if z.shape[1]!=len(self.totals):
            raise ValueError('wrong feature count')
        if self.count*int(abs(z).max()) + max(map(abs,self.totals))>LIMIT:
            raise ArithmeticError('unsafe centering')
        return product(self.count*z-np.array(self.totals),bank(self.factors).T)

    def fold(self,inputs=None):
        """Use Python integers for the one-time composition, check the exported result."""
        matrix = bank(self.factors)
        m = matrix.shape[1]
        source = bank(inputs) if inputs is not None else np.eye(m,m+1,dtype=np.int64)
        if len(source)!=m:
            raise ValueError('unexpected input head')
        result = self.count*(matrix.astype(object) @ source.astype(object))
        result[:,-1] -= matrix.astype(object) @ np.asarray(self.totals,dtype=object)
        if any(abs(x)>LIMIT for x in result.flat):
            raise ArithmeticError('export overflow')
        return head(result.astype(np.int64))


def fit(z,labels,classes,scale):
    z=integer_matrix(z)
    if (type(classes) is not int or not 1<classes<=len(z) or type(scale) is not int or scale<=0
            or type(labels) is not np.ndarray or labels.shape!=(len(z),)
            or labels.dtype.kind not in 'iu' or labels.min()<0 or labels.max()>=classes
            or len(set(labels.tolist()))!=classes):
        raise ValueError('invalid teaching sequence')
    n=len(z)
    if 2*n*int(abs(z).max())>LIMIT:
        raise ArithmeticError('unsafe lessons')
    totals=z.sum(axis=0)
    design=(n*z-totals).astype(np.float64)/n/scale
    gram=design.T@design
    penalty=np.trace(gram)/n
    if not penalty>0:
        raise ValueError('no predictive variation')
    gram.flat[::gram.shape[1]+1]+=penalty
    target=np.eye(classes)[labels]
    weights=np.rint(UNIT*np.linalg.solve(gram,design.T@target).T)
    if not np.all(np.isfinite(weights)) or np.max(abs(weights))>=2**63:
        raise ArithmeticError('invalid fitted coefficients')
    return Layer(head(weights.astype(np.int64)),tuple(totals.tolist()),n)
