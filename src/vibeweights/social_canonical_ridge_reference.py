"""Prospective exact rational small local ridge reference.

Separate version, never used to reconstruct or silently replace legacy weights.
Input features are exact binary32 values; rational mass and lambda=1/20.
No BLAS, floating-point reductions or host-specific solver.
"""
from fractions import Fraction
import math
import struct
from .dialogue_learning import pin

POLICY="local-canonical-rational-ridge-reference-v1"
RIDGE=Fraction(1,20)
PER_SIGN=16
SCAN=512
MAX_WIDTH=130
MAX_ROWS=48

def _f32(x):
    if type(x) not in (int,float) or not math.isfinite(x):
        raise ValueError("finite binary32 operand")
    try:v=struct.unpack("!f",struct.pack("!f",x))[0]
    except (OverflowError,struct.error) as e:raise ValueError("binary32 operand") from e
    if v!=x:raise ValueError("exact binary32 operand required")
    return Fraction(v)

def round_binary32(x):
    """Exact rational round to nearest, ties even; canonical positive zero."""
    x=Fraction(x)
    if not x:return 0.
    sign=int(x<0);n=abs(x.numerator);d=x.denominator
    e=n.bit_length()-d.bit_length()
    if (n<(d<<e) if e>=0 else (n<<(-e))<d):e-=1
    if e>127:raise ValueError("binary32 overflow")
    shift=149 if e< -126 else 23-e
    a,b=(n<<shift,d) if shift>=0 else (n,d<<(-shift))
    q,r=divmod(a,b)
    if 2*r>b or (2*r==b and q&1):q+=1
    if e< -126:
        if q>1<<23:raise ValueError("invalid subnormal rounding")
        bits=q
    else:
        if q==1<<24:q>>=1;e+=1
        if e>127:raise ValueError("binary32 overflow")
        if not (1<<23)<=q<(1<<24):raise ValueError("invalid normal rounding")
        bits=((e+127)<<23)|(q-(1<<23))
    if bits==0:return 0.
    return struct.unpack("!f",struct.pack("!I",(sign<<31)|bits))[0]

def _dot(a,b):return sum((x*y for x,y in zip(a,b,strict=True)),Fraction(0))

def score(weights,features):
    if not 1<=len(weights)==len(features)<=MAX_WIDTH:raise ValueError("bounded exact local score")
    return round_binary32(_dot([_f32(v) for v in weights],[_f32(v) for v in features]))

def _solve(gram,target):
    # SPD rational Gram: positive pivots without row-order ambiguity.
    a=[list(r)+[y] for r,y in zip(gram,target,strict=True)];n=len(a)
    for k in range(n):
        p=a[k][k]
        if p<=0:raise ValueError("nonpositive rational pivot")
        for i in range(k+1,n):
            q=a[i][k]/p
            if q:
                for j in range(k+1,n+1):a[i][j]-=q*a[k][j]
            a[i][k]=Fraction(0)
    out=[Fraction(0)]*n
    for i in range(n-1,-1,-1):
        out[i]=(a[i][-1]-_dot(a[i][i+1:n],out[i+1:]))/a[i][i]
    return out

def fit(current,history):
    return _fit(current,history,_solve)


def _fit(current,history,solver,gram_builder=None):
    """Newest-first actual observed local rows, no labels for withheld text.
    Each row=(exact binary32 feature list, finite target in [-1,1]).
    Same sign balancing and dedup order as the legacy experimental operator.
    """
    if len(history)>=SCAN:raise ValueError("bounded history")
    width=len(current[0])
    if not 1<=width<=MAX_WIDTH:raise ValueError("bounded feature width")
    groups={-1:[],0:[],1:[]};seen=set()
    for x,y in [current,*history]:
        if len(x)!=width or type(y) not in (float,int) or not math.isfinite(y) or not -1<=y<=1:
            raise ValueError("bounded actual observation")
        a=[_f32(v) for v in x]
        norm=_dot(a,a)
        if not 0<norm<=Fraction("1.000001")**2:raise ValueError("bounded feature norm")
        key=pin([list(x),float(y)]);sign=int(y>0)-int(y<0)
        if key not in seen and len(groups[sign])<PER_SIGN:
            seen.add(key);groups[sign].append((a,Fraction(y),key))
    n=sum(map(len,groups.values()));nonempty=sum(bool(v) for v in groups.values())
    if not 1<=n<=MAX_ROWS:raise ValueError("bounded selected rows")
    xs=[];ys=[];mass=[];ids=[]
    for group in groups.values():
        for x,y,k in group:
            xs.append(x);ys.append(y);ids.append(k);mass.append(Fraction(n,nonempty*len(group)))
    # Exact dual identity: (XX^T + lambda D^-1) alpha = y, w=X^T alpha.
    # Matrix dimension is number of retained observations (<=48), not width.
    gram=[[_dot(x,z) for z in xs] for x in xs] if gram_builder is None else gram_builder(xs)
    for i in range(n):gram[i][i]+=RIDGE/mass[i]
    alpha=solver(gram,ys)
    w=[round_binary32(_dot(list(col),alpha)) for col in zip(*xs,strict=True)]
    return w,dict(policy=POLICY,ridge="1/20",rounding="binary32-nearest-even-canonical-zero",
        observations=n,sign_counts={str(k):len(v) for k,v in groups.items()},
        selected_observation_sha256=ids,weight_sha256=pin(w))
