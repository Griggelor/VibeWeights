"""Small reusable expression library. Layers are grown from examples, never from task ids."""
import numpy as np
from .ground11av import good

UNARY={'abs':np.abs,'sqrt':lambda v:np.sqrt(np.maximum(v,0))}
PAIR={'plus':np.add,'minus':np.subtract,'times':np.multiply,'min':np.minimum,'max':np.maximum}


def evaluate(expr,x):
    if isinstance(expr,int):
        return x[:,expr]
    op,*args=expr
    return (UNARY if op in UNARY else PAIR)[op](*(evaluate(a,x) for a in args))


def discover(x,y,previous,depth=3,width=128):
    # Finite search budget for one lesson. Width, arity, operators and depth are extensible.
    store=[]
    seen=set()
    def admit(expr,v):
        if not np.isfinite(v).all() or abs(v).max()>1e15:
            return False
        key=np.round(v[:16],8).tobytes()
        if key in seen:
            return False
        seen.add(key)
        store.append((expr,v))
        return True
    for expr in [*range(x.shape[1]),*previous]:
        v=evaluate(expr,x)
        if admit(expr,v) and good(v,y).all():
            return expr,len(seen)
    start=0
    for _ in range(depth):
        before=len(store)
        def candidates():
            for i in range(start,before):
                e,v=store[i]
                for name,fn in UNARY.items():
                    yield [name,e],fn(v)
                for j in range(i+1):
                    f,w=store[j]
                    for name,fn in PAIR.items():
                        yield [name,e,f],fn(v,w)
                    yield ['minus',f,e],w-v
        for expr,v in candidates():
            if admit(expr,v) and good(v,y).all():
                return expr,len(seen)
        def cost(item):
            v=item[1]
            return np.mean(np.abs(v-y)/(1+np.abs(y)))
        store[before:]=sorted(store[before:],key=cost)[:width]
        start=before
    return None,len(seen)
