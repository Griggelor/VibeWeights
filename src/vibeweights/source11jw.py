"""A post-hoc check for weakly matching sources. No active publication path."""
from .partial11ju import products,threshold


def background(left,right):
    cutoff = threshold(left,right)
    m = products(left,right)
    m.flat[::len(m)+1] = -2**62
    return cutoff, int((m.max(axis=0)>cutoff).sum()+(m.max(axis=1)>cutoff).sum())


def accept(arm,matched,present,n,false):
    if (any(type(x) is not int for x in (matched,present,n,false)) or n<2 or
            not 0<=matched<=present<=n or not 0<=false<=2*n):
        raise ValueError('inconsistent source census')
    if arm=='quarter':
        return 4*matched>=n
    if arm=='present':
        return bool(present and 4*matched>=present)
    if arm=='adaptive':
        # matched/n > p + 2 sqrt(p*(1-p)/n), p=false/(2*n).
        excess = 2*matched-false
        return excess>0 and n*excess**2>4*false*(2*n-false)
    raise ValueError('unknown source policy')
