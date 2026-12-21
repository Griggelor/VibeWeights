"""Private choice of how many practice passes to retain, after local confirmation."""
from math import fsum

from .school10 import require


def losses(predictions,labels):
    n = len(labels)
    require(n>0 and all(type(y) is int and y in (0,1) for y in labels),"missing evaluation")
    require(len(predictions)==3 and all(len(row)==n and
            all(type(p) in (float,int) and 0<=p<=1 for p in row) for row in predictions),
            "invalid candidate predictions")
    return [fsum((p-y)**2 for p,y in zip(row,labels,strict=True))/n for row in predictions]


def best(scores):
    require(len(scores)==3 and all(type(x) in (float,int) and 0<=x<=1 for x in scores),
            "expected three losses")
    return min((1,0,2),key=lambda j:round(scores[j],12))


def bank(history,mode):
    """Only complete local pairs count. A missing half revokes both forever."""
    require(mode in ("recent","review","shuffled") and 1<=len(history)<=24,"invalid review")
    points,labels = [],[]
    for xs,ys in history[-1:] if mode=="recent" else history:
        require(len(xs)==len(ys)==2 and
                all(y is None or type(y) is int and y in (0,1) for y in ys),"invalid evidence")
        if None not in ys:
            points.extend(xs)
            labels.extend(ys[::-1] if mode=="shuffled" else ys)
    require(len(set(points))==len(points),"repeated evaluation")
    return points,labels
