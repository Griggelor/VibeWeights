"""Ask for binary counterexamples distinguishing executable hypotheses."""
import math
from . import intent12 as base

NUMBER = [('4','4'),('5','2'),('2','5'),('1','8'),('6','1'),('0','7'),
          ('8','0'),('3','3'),('2','2'),('7','3'),('1','1'),('3','6')]
WORDS = [('air','sea'),('red','deep'),('rain','sky'),('ab','ba'),('bee','be'),
         ('be','bee'),('ant','bee'),('oak','tree'),('mine','now'),('a','b'),
         ('time','fire'),('bold','red')]


def ranking(student,text,x):
    models,head = student
    tag = base.e.kind(x)
    scores = {k:v for v,k in base.language.rank(head,text)}
    return sorted(((scores.get(k,0.),k) for k,m in models.items() if m[0]==tag),
                  key=lambda p:(-p[0],p[1]))


def ask(student,text,x,confirm,*,policy='active',limit=4):
    """Use no actual answer to x. Every response is a bool or explicitly absent."""
    if policy not in ('active','uniform','serial','fixed') or type(limit) is not int or limit<1:
        raise ValueError('bad question policy')
    tag = base.e.kind(x)
    pool = [p for p in (NUMBER if tag=='number' else WORDS) if p!=tuple(x)]
    if limit>len(pool):
        raise ValueError('too many questions')
    order = ranking(student,text,x)
    if not order:
        return None,[]
    weights = {k:math.exp(5*v) if policy!='uniform' else 1. for v,k in order}
    models = student[0]
    active = list(weights)
    history = []
    yes = 0

    def guess(pair,ident):
        return base.e.infer(models[ident],pair)

    for turn in range(limit):
        if not active and policy!='fixed':
            break
        if policy=='fixed':
            pair = pool[0]
            y = guess(pair,order[min(turn//2,len(order)-1)][1])
        elif policy=='serial':
            pair = pool[0]
            y = guess(pair,active[0])
        else:
            total = math.fsum(weights[k] for k in active)
            options = []
            for p in pool:
                groups = {}
                for k in active:
                    groups.setdefault(guess(p,k),[]).append(k)
                for answer,ids in groups.items():
                    mass = math.fsum(weights[k] for k in ids)
                    # Reserve enough remaining opportunities for two confirmations.
                    score = mass if limit-turn<=2-yes else min(mass,total-mass)
                    options.append(((score,mass,len(groups)),p,answer))
            _,pair,y = max(options,key=lambda item:item[0])
        pool.remove(pair)
        bit = confirm(pair,y)
        if bit is not None and type(bit) is not bool:
            raise ValueError('bad verdict')
        history.append((pair,y,bit))
        if bit is not None:
            active = [k for k in active if (guess(pair,k)==y)==bit]
            yes += int(bit)
    return (active[0] if len(active)==1 and yes>=2 else None),history


def identify(bank,x,example,confirm):
    """Ask one full example, then verify the matching operation on a contrast."""
    tag = base.e.kind(x)
    models = [m for m in bank if m[0]==tag]
    pool = [p for p in (NUMBER if tag=='number' else WORDS) if p!=tuple(x)]
    if not models:
        return None
    pair = base.e.distinguish(models,pool,[])
    y = example(pair)
    if type(y) is not str or not y.strip():
        return None
    matches = [m for m in models if base.e.infer(m,pair)==y]
    if len(matches)!=1:
        return None
    candidate = matches[0]
    pool.remove(pair)

    def form(p):
        a,b = map(int,p) if tag=='number' else map(len,p)
        return (a>b)-(a<b)

    # Break ties against projections and simple transformations of either input.
    def score(p):
        a,b = p
        out = base.e.infer(candidate,p)
        projections = (a,b,a[::-1],b[::-1])
        return (form(p)!=form(pair),len(set(projections)),len(set(a+b)),len(out))
    other = max(pool,key=score)
    ok = confirm(other,base.e.infer(candidate,other))
    if ok is not None and type(ok) is not bool:
        raise ValueError('bad verdict')
    return base.e.digest(candidate) if ok is True else None
