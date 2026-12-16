"""Prospective scalar reference; never substitutes historical replay scores.

Compute the exact real dot product of finite binary32 operands, then round
once to binary32 round-to-nearest, ties-to-even. Integer accumulation avoids
SIMD/BLAS reduction order, intermediate FP32 rounding and FMA dependence.
Canonical positive zero; overflow is refused. No existing learner uses it.
"""
import math
import struct
from .dialogue_learning import require

CONTRACT='canonical-fp32-dot-exact-sum-rne-v1'
MAX_WIDTH=260

def units(value):
    """Integer coefficient in units of 2**-149 for an exact finite FP32."""
    require(type(value) in (float,int) and math.isfinite(value),'finite binary32 operand')
    try:raw=struct.pack('>f',value)
    except (OverflowError,struct.error):require(False,'exact finite binary32 operand')
    require(struct.unpack('>f',raw)[0]==value,'exact binary32 operand required')
    bits=int.from_bytes(raw,'big')
    e=(bits>>23)&255;f=bits&((1<<23)-1)
    require(e!=255,'finite binary32 exponent')
    n=f if e==0 else ((1<<23)|f)<<(e-1)
    return -n if bits>>31 else n

def rounded(acc):
    """Round exact integer * 2**-298 directly, without double rounding."""
    if acc==0:return 0.
    n=abs(acc);shift=max(149,n.bit_length()-24)
    q,r=divmod(n,1<<shift);half=1<<(shift-1)
    if r>half or (r==half and q&1):q+=1
    if not q:return 0.
    require(q.bit_length()+shift<=426,'canonical FP32 dot overflow')
    # q <= 2**24; exact binary64 representation of the rounded FP32 value.
    result=math.ldexp(float(q),shift-298)
    require(result<=float.fromhex('0x1.fffffep127'),'canonical FP32 dot overflow')
    return -result if acc<0 else result

def dot(a,b):
    require(type(a) in (tuple,list) and type(b) in (tuple,list)
        and len(a)==len(b) and 1<=len(a)<=MAX_WIDTH,'bounded exact scalar width')
    return rounded(sum(units(x)*units(y) for x,y in zip(a,b,strict=True)))
