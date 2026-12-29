"""Audit only. Record changed keys, independently of the episode accounting."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[4]/'scripts'))
import choice11gc as lab
from vibeweights.assess11fa import PRICE, encode


def trace():
    models,heads,predictor = lab.fr.fit.load(),lab.load(),lab.fy.load()[0]
    ep = lab.fr.ep
    ids = { (w,c):40*i+2*t+j for i,w in enumerate(ep.WORLDS)
            for t in range(ep.TURNS) for j,c in enumerate(ep.cues(t)) }
    events = []
    for seed,j,g,p,parent,state,kind,arrival in lab.cases(lab.TEST):
        o,topics,window,first,left,plan,n = lab.setup(models,seed,p,parent,state)
        stream = lab.traffic(seed,j,kind)
        early = lab.choices(heads,predictor,o,topics,window,first,left,plan,n)
        for t in range(arrival):
            lab.demand(window,next(stream))
        later = lab.choices(heads,predictor,o,topics,window,first,left,plan,n)
        # Reconstruct each changed response from its actual teacher function,
        # without calling episode(), Branch.buy() or the result summarizer.
        cache = {}
        def answer(i,a):
            if (i,a) not in cache:
                c = o[i].case
                r = lab.fr.fa.request(seed,g,p,parent,c,a) if PRICE[a] else None
                if a=='keep' or a=='check' and r is True:
                    r = lab.fr.answer(parent,c.key)
                elif a!='teach':
                    r = None
                cache[i,a] = r
            return cache[i,a]
        changes = []
        for view in (early,later):
            for name in lab.ARMS:
                keys = [ids[o[i].case.key] for i,(a,b) in enumerate(zip(view[name],plan,strict=True))
                        if a!=b and answer(i,a)!=answer(i,b)]
                changes.append(bytes(sorted(keys)).hex())
        events.append(' '.join(changes))
    return dict(schema='gc-changes-1',arms=lab.ARMS,rows=events)


if __name__=='__main__':
    print(encode(trace()).decode())
