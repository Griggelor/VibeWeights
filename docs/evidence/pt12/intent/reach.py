"""Counterexamples beyond the local range. No dependence on subject or test target."""
from vibeweights import clarify12 as c, explore12 as e


def extrapolate(history,x,*,target=False):
    seen = {p for p,_,_ in history}|{tuple(x)}
    if e.kind(x)=='number':
        # Cross one new order of magnitude beyond all probes in the dialogue.
        width = max((len(s) for p,_,_ in history for s in p),default=1)
        if target:
            # Extrapolate at least as far as the actual arguments, without asking x.
            width = max(width+1,max(map(len,x)))
            for b in ('2','3','7','5'):
                pair = ('9'*min(width,12),b)
                if pair not in seen:
                    return pair
            return None
        for scale in range(min(width,11),12):
            pair = (str(10**scale+1),str(10**scale-1))
            if pair not in seen:
                return pair
    else:
        size = max((len(s) for p,_,_ in history for s in p),default=1)
        for width in range(size+1,101):
            # Overlapping boundary, same length, reverse lexical order.
            pair = ('z'+'a'*(width-1),'a'*(width-1)+'z')
            if pair not in seen:
                return pair
    return None


def dialogue(student,x,confirm,*,limit=6,extra=1,target=False):
    if type(extra) is not int or extra<0:
        raise ValueError('bad extension')
    ident,trace = c.ask(student,'',x,confirm,policy='uniform',limit=limit)
    if ident:
        for _ in range(extra):
            p = extrapolate(trace,x,target=target)
            if p is None:
                return None,trace
            y = e.infer(student[0][ident],p)
            ok = confirm(p,y)
            if ok is not None and type(ok) is not bool:
                raise ValueError('bad verdict')
            trace.append((p,y,ok))
            if ok is not True:
                return None,trace
    return ident,trace
