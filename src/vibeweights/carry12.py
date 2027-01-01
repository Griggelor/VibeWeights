"""Private threshold neuron. Only its three coefficients survive detachment."""
from math import gcd, isfinite
from functools import reduce


def valid(weights):
    return (type(weights) is list and len(weights)==3
            and all((type(v) is int and abs(v)<=127) or (type(v) is float and isfinite(v) and abs(v)<=1e100) for v in weights))


def predict(weights, a, b, carry):
    if (not valid(weights) or type(a) is not int or type(b) is not int or
            not 0<=a<=9 or not 0<=b<=9 or type(carry) is not int or carry not in (0,1)):
        raise ValueError('invalid carry neuron or operands')
    x, y, bias = weights
    return int(x*a + y*(b+carry) + bias > 0)


def compact(weights):
    """Search increasing integer scales. Require exact agreement on the entire domain."""
    pattern = [predict(weights,a,b,c) for a in range(10) for b in range(10) for c in (0,1)]
    def agrees(candidate):
        return pattern==[predict(candidate,a,b,c) for a in range(10)
                         for b in range(10) for c in (0,1)]
    scale = max(map(abs,weights))
    if not scale:
        return [0,0,0]
    for limit in range(1,128):
        rounded = [round(w/scale*limit) for w in weights]
        for offset in (0, -1, 1):
            candidate = rounded[:2]+[rounded[2]+offset]
            if max(map(abs,candidate))<=127 and agrees(candidate):
                divisor = reduce(gcd,candidate) or 1
                return [v//divisor for v in candidate]
    return weights.copy()
