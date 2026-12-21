"""Re-evaluate a change on the head's own paid checks. Never update on these."""
from math import fsum
from .progress11g import estimate, select
from .school10 import require


def choose(mode,history,order):
    if mode!="local":
        return select(dict(memory="progress",shuffled="progress",opposite="reverse").get(mode,mode),
                      history,order)
    # Validate the full order and completed history before filtering the sources.
    select("progress",history,order)
    local = [s for s in order if s in ("own","make")]
    require(all(s in local for s,_ in history),"foreign source in local control")
    n = len(history)+1
    if n in (1,2,5,10,15,20):
        return local[n-1 if n<=2 else (n//5-1)%2]
    return max(local,key=lambda s:round(estimate(history,s),12))


def reduction(before,after,answers):
    """Return both the regularized and unregularized gain."""
    n = len(answers)
    require(2<=n<=48 and n%2==0 and len(before)==len(after)==n,
            "incomplete probe archive")
    require(all(type(y) is int and y in (0,1) for y in answers),"invalid memory label")
    require(all(type(v) in (float,int) and 0<=v<=1 for seq in (before,after) for v in seq),
            "invalid forecast")
    total = fsum((p-y)**2-(q-y)**2 for p,q,y in zip(before,after,answers,strict=True))
    return total/(n+16),total/n
