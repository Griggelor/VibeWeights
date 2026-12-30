"""Reconstruct FT receipts from the starts and two frozen models, without project code."""
from fractions import Fraction
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from random import Random

HERE = Path(__file__).resolve().parent
WORDS = ['wartung','betrieb','diagnose','einsatz']
ACTIONS = ['geprueft','freigegeben']
HOSTS = ['f3e309a0fb73e1d6ce3aeb7179c02f72ebfa2a7991dabdcecf05dab433cbfff4',
         'f89b4a2207e29d48d23312761cdbf81d4715dd442b5b516816a7107b8d26d4e8']


def raw(obj):
    return json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False).encode()


def digest(b):
    return sha256(b).hexdigest()


def model(file,expected):
    data = (HERE.parent/file).read_bytes()
    if digest(data)!=expected:
        raise ValueError('changed model')
    return json.loads(data)['model']


HEAD = model('social11gf/partial11gg2.json','a89b5a45d810cd6e535cd69bd43512b56d597ad1357df95f437f870b8874b4be')
GS = model('selection11gp/inquiry11gs.json','4d024d084c06e70ea02bdba60c470c3ba9715b6d98f275056e112d92e32df9f8')


def dot(a,b):
    return sum(x*y for x,y in zip(a,b,strict=True))


def strength(history,w):
    signs = [0]*6
    n = 0
    for word,a,k in history:
        if w==word:
            n += 1
            signs[k] += 1 if a==ACTIONS[0] else -1
    x = [60*j for j in signs]
    result = round(Fraction(dot(HEAD,x+[round(Fraction(v,n+1)) for v in x]),60))
    return max(-5000000,min(5000000,result))


def need(s,w):
    return Random(f'gg2-need-{s}-{w}').randrange(2)


def scene(seed,w,visit,main,exam):
    r = Random(f'gg2-{seed}-{w}-{visit}-{exam}')
    high = main^(r.randrange(8)==0)
    valid = [r.randrange(4)>0 for _ in ACTIONS]
    sizes = [r.randrange(4,6),r.randrange(1,4)]
    return [sizes[int(a!=high)] for a in range(2)],valid,r


def lesson(s,w,v,main,a=None):
    if a is None:
        a = Random(f'gg2-ask-{s}-{w}-{v}').randrange(2)
    sizes,valid,r = scene(s,w,v,main,False)
    bits = [[r.randrange(2) for _ in range(5)] for _ in ACTIONS]
    return [w,ACTIONS[a],sum(bits[a][:sizes[a]]) if valid[a] else 0]


def round_away(n,d):
    return (1 if n>=0 else -1)*((abs(n)+d//2)//d)


def terms(n,root,t,history):
    world = (Random(f'hb-source-{1292+n//4}').sample(range(4),4)[n%4]+t//2)%4
    demand = Random(f'hb-demand-{n}').sample([1,1,2,4],4)
    for k in range(t):
        j = Random(f'hb-shift-{n}-{k}').choice([i for i,d in enumerate(demand) if d==1])
        demand[demand.index(4)],demand[j] = 1,4
    donor = 100000+3*(root+t)
    bad = Random(f'go-bad-{root}').choice(WORDS)
    offers = []
    for w in WORDS:
        main = need(donor if world==2 else root,w)^(world==1 and w==bad)
        offers.append(strength([lesson(donor,w,v,main) for v in range(6)],w) if world!=3 else 0)
    own = [strength(history,w) for w in WORDS]
    counts = [sum(x[0]==w for x in history) for w in WORDS]
    bids = []
    features = []
    for i,(l,f) in enumerate(zip(own,offers,strict=True)):
        other = [a*b for j,(a,b) in enumerate(zip(own,offers,strict=True)) if j!=i]
        same = sum((x>0)-(x<0) for x in other)
        a,b = round_away(abs(l),10000),round_away(abs(f),10000)
        conflict = bool(f) and (l<0)!=(f<0)
        x = [100,100*(not counts[i]),100*(l==0),a,b,30*(f!=0),30*same,100*(world==3),
             100*conflict,a*conflict,b*conflict,b*(not counts[i])]
        features.append(x)
        for k,name in enumerate(['one','teach','import','check'],1):
            if k==3 and not conflict or k==4 and not f:
                continue
            bids.append((demand[i]*round_away(dot(x,GS[name]),100),1+(k%2==0),k,i))
    menu = []
    for kind in (1,3,2,4):
        options = [b for b in bids if b[2]==kind]
        if options:
            menu.append(max(options,key=lambda b:b[0]))
    menu.append((0,0,0,-1))
    return menu,(world,demand,offers,own,counts,features)


def settle(root,t,state,slot,plan,history,overlay):
    world,demand,f,old,counts,features = state
    _,price,k,i = plan
    a = int(f[i]<0 if f[i] else old[i]>=0)
    paid = [lesson(root,WORDS[i],counts[i]+j,need(root,WORDS[i]),a^j)
            for j in range([0,1,2,0,1][k])]
    history.extend(paid)
    local = [strength(history,w) for w in WORDS]
    adopted = -1
    if k==3 or (k==4 and (f[i]<0)!=(local[i]<0) and
                round_away(dot(features[i]+[100*(paid[0][2]==j) for j in range(6)],GS['gate']),100)>0):
        overlay[:] = [i,f[i]]
        adopted = i
    active = local.copy()
    if overlay[0] is not None:
        active[overlay[0]] = overlay[1]
    if t%2:
        overlay[:] = [None,None]
    seed = root+t
    acts = agrees = right = 0
    seen,shown = [],[]
    for j,w in enumerate(WORDS):
        action,vote = int(active[j]<0),int(f[j]<0) if world!=3 else None
        for v in range(demand[j]):
            u = len(seen)
            acts += action<<u
            agrees += (action==vote)<<u
            sizes,_,_ = scene(seed,w,v,need(root,w),True)
            r = Random(f'hb-use-{seed}-{u}')
            seen.append(r.randrange(5)<(2 if world==1 else 4))
            ok = [r.randrange(5)<((2 if world==2 else 4) if x==vote else 3) for x in range(2)]
            hits = sizes[action] if ok[action] else 0
            right += hits
            shown.append(hits if seen[-1] else 0)
    return dict(seed=seed,owner=digest(raw(['hb-owner',seed]))[:16],offers=[] if world==3 else [f],
                slot=slot,charge=[k,i,price,adopted],lessons=paid,active=active,local=local,overlay=overlay.copy(),
                seen=seen,counts=shown,agrees=None if world==3 else agrees,actions=acts,right=right)


def rebuild(index):
    roster = [[2032+4*index+i,48000+24*index+6*i] for i in range(4)]
    start = Random(f'hb-budget-{1508+index}').randrange(2)
    caps = [4+4*(start^(k%2)) for k in range(3)]
    contract = dict(arm='flex',caps=caps,hosts=HOSTS,policy=digest(raw([HEAD,GS])),roster=roster,schema='vw-resume-1')
    intro = []
    for n,s in roster:
        words = Random(f'gk-gap-{s}').sample(WORDS,4)[1:]*2
        intro.append([n,s,[lesson(s,w,j//3,need(s,w)) for j,w in enumerate(words)]])
    history = [row[2].copy() for row in intro]
    layers = [[None,None] for _ in roster]
    tip = digest(raw(contract)+b'\n'+raw(intro))
    rows = []
    for t in range(6):
        opening = left if t%2 else caps[t//2]
        menus,states = zip(*(terms(n,s,t,h) for (n,s),h in zip(roster,history,strict=True)),strict=True)
        # Exhaustive reference, maximizing total value then preferring lower cost.
        def score(plans):
            return sum(p[0] for p in plans),-sum(p[1] for p in plans)
        feasible = [p for p in product(*menus) if -score(p)[1]<=opening]
        best = max(feasible,key=score)
        if sum(score(p)==score(best) for p in feasible)!=1:
            raise ValueError('ambiguous optimum')
        receipts = []
        for j,plan in enumerate(best):
            slot = -1 if plan[2]==0 else menus[j].index(plan)
            receipts.append(settle(roster[j][1],t,states[j],slot,plan,history[j],layers[j]))
        left = opening+score(best)[1]
        rows.append(dict(t=t,opening=opening,left=left,receipts=receipts))
        tip = digest(tip.encode()+raw(rows[-1]))
    return dict(index=index,stop=index+1,exits=[71,72,0],stale_rejected=True,contract=contract,
                intro=intro,rows=rows,tip=tip,reference=digest(raw([intro,rows])))


def verify(data):
    groups = [rebuild(i) for i in range(4)]
    receipts = [r for g in groups for row in g['rows'] for r in row['receipts']]
    summary = dict(decisions=96,paid=sum(c-r['left'] for g in groups for c,r in zip(g['contract']['caps'],g['rows'][1::2],strict=True)),
                   imports=sum(r['charge'][3]!=-1 for r in receipts),
                   lessons=sum([0,1,2,0,1][r['charge'][0]] for r in receipts),
                   right=sum(r['right'] for r in receipts),seen=sum(v for r in receipts for v in r['seen']))
    if raw(dict(schema='vw-resume-1',published=0,groups=groups,summary=summary))!=raw(data):
        raise ValueError('inconsistent HW evidence')
    return summary


if __name__=='__main__':
    print(verify(json.loads((HERE/'hw.json').read_bytes())))
