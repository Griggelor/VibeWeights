"""Recompute the fits from sufficient statistics and the decisions' accounting."""
from collections import Counter
from functools import lru_cache
from copy import deepcopy
from decimal import Decimal, localcontext
from hashlib import sha256
import json
from pathlib import Path
from random import Random

HERE = Path(__file__).resolve().parent
FIELDS = 'right wrong open lost rare_right rare_wrong rare_open paid missing own teach delayed changed before_right before_wrong'.split()
A = 'learned direct stop rotate no_fee equal list periods simple predict gated total latest shuffled'.split()
B = 'learn_count learn_count_fixed learn_fy learn_fy_fixed old_count old_count_fixed old_fy old_fy_fixed list'.split()
KINDS = ['stable','small','brief','repeat']


def require(condition):
    if not condition:
        raise ValueError('inconsistent GC archive')


def wire(obj):
    return json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False).encode()


def solve(s):
    # Gaussian elimination with decimal arithmetic, not the experimental NumPy solver.
    n = 22
    g,r = s['gram'],s['rhs']
    require(len(g)==len(r)==n and len(s['labels'])==3 and sum(s['labels'])==s['n']>0)
    require(g[0][0]==s['n']*128**2 and r[0]==[128*(s['labels'][2]-4*s['labels'][0])]*2)
    require(all(len(row)==n for row in g) and all(len(row)==2 for row in r))
    require(all(type(x) is int for m in [g,r] for row in m for x in row))
    require(all(g[j][i]==g[i][j] for j in range(n) for i in range(n)))
    with localcontext() as ctx:
        ctx.prec = 70
        m = [[Decimal(x+4*128**2*(i==j)) for j,x in enumerate(row)]
             + [Decimal(x*128) for x in r[i]] for i,row in enumerate(g)]
        for k in range(n):
            require(m[k][k]>0)
            m[k] = [v/m[k][k] for v in m[k]]
            for j in range(n):
                if j!=k:
                    m[j] = [x-m[j][k]*y for x,y in zip(m[j],m[k],strict=True)]
        return [[float(round(row[n+t],9)) for row in m] for t in (0,1)]


def training(data,model):
    require(data['schema']=='vw-gc-training-1' and model['schema']=='vw-gc-heads-1')
    require(data['source']==sha256((HERE.parent/'demand11fr/models.json').read_bytes()).hexdigest())
    require(len(data['training'])==768 and len(data['receipts'])==64)
    for i,(kind,at,paid,limit,slots,visits,reports) in enumerate(data['training']):
        seed,j = divmod(i,16)
        seed += 704
        rng = Random(f'GC-when-{seed}-{j}')
        expected = Random(f'GC-date-{seed}-{j}').randint(6,14) if rng.randrange(2) else 0
        arm = Random(f'GC-order-{seed}-{j}').choice(['stop','list','periods','explore','explore'])
        require(kind==arm and at==expected and 0<=paid<=limit<=6 and 0<=reports<=visits<=slots)
        require(kind not in ('list','periods') or paid==limit)
    require(sum(s['n'] for s in data['stats'].values())==sum(x[-1] for x in data['training']))
    rows = [solve(data['stats'][a]) for a in ('keep','check','teach')]
    heads = [wire(dict(schema='vw-choice-1',scale=128,weights=[r[i] for r in rows])).decode()
             for i in range(2)]
    require(heads==data['heads']==model['heads'] and heads[0]!=heads[1])


def comparison(totals,idx,arms):
    results = {}
    for j in range(idx+1,len(arms)):
        d = sorted(t[idx]-t[j] for t in totals)
        results[arms[j]] = [sum(d),sum(d[:-2]),sum(x>0 for x in d),sum(x<0 for x in d)]
    return dict(results=results,passed=all(d>0 and t>0 and w>l for d,t,w,l in results.values()))


def distribution(seed):
    kinds = KINDS*4
    Random('GC-layout-'+str(seed)).shuffle(kinds)
    return [(kind,Random(f'GC-date-{seed}-{i}').randint(6,14)) for i,kind in enumerate(kinds)]


def audit(row,first,at):
    require(all(type(v) is int and v>=0 for v in row))
    r,w,o,l,rr,rw,ro,c,m,own,teach,delay,change,br,bw = row[:15]
    require(r+w+o==640 and l<=br<=640-bw and br-l<=r and l<=w+o)
    require(rr<=r and rw<=w and ro<=o and change<=1 and c>=first)
    require(m<=c-teach and own+2*teach<=c and delay==(c-first if at else 0))
    return r-4*w-c


def header(data,arms):
    require(data['published']==0 and data['arms']==arms and len(data['starts'])==32)
    for key,path in [('model',HERE/'model11gc.json'),('forecast',HERE.parent/'demand11fr/weights.json')]:
        require(data[key]==sha256(path.read_bytes()).hexdigest())


@lru_cache(maxsize=1024)
def visits(seed,j,kind):
    layout = Random(100000*seed+12)
    order = list(range(4))
    layout.shuffle(order)
    preferred = {w:layout.randrange(2) for w in order}
    rng = Random(f'GC-stream-{seed}-{j}')
    first = rng.randint(4,9)
    blocks = []
    for t in range(20):
        elapsed = t-first
        prob = {'stable':0, 'brief':int(elapsed in (0,1)), 'small':.2 if elapsed>=0 else 0,
                'repeat':int(elapsed>=0 and elapsed%6 in (0,1,2))}[kind]
        events = []
        for _ in range(32):
            changed = rng.random()<prob
            rank = rng.choices(range(4),[1,2,5,10] if changed else [10,5,2,1])[0]
            role = (preferred[order[rank]]+int(changed)+int(rng.random()>=.8))%2
            events.append(40*order[rank]+2*rng.randrange(20)+role)
        blocks.append(Counter(events))
    histogram = sum(blocks,Counter())
    return blocks,sum(x for x in histogram.values() if x<=2)


def exam(data,trace):
    require(trace['schema']=='gc-changes-1' and trace['arms']==A and len(trace['rows'])==512)
    header(data,A)
    require(data['schema']=='vw-gc-1' and data['fields']==FIELDS+['effect','different','gained','displaced'])
    require(data['source']==sha256((HERE.parent/'demand11fr/models.json').read_bytes()).hexdigest())
    totals = [[],[]]
    for i,(seed,episodes) in enumerate(data['starts']):
        require(seed==752+i and len(episodes)==16)
        here = [[0]*len(A),[0]*len(A)]
        for j,(event,design) in enumerate(zip(episodes,distribution(seed),strict=True)):
            kind,when,cap,left,early,late,values = event
            require((kind,when)==design and 0<=left<=cap<=6)
            require(all(type(k) is int for k in early+late))
            require(list(dict.fromkeys(early+late))==list(range(len(values))))
            require(len(set(map(tuple,values)))==len(values))
            ledger = trace['rows'][16*i+j].split(' ')
            require(len(ledger)==len(A)*2)
            records,rare = visits(seed,j,kind)
            invariant = set()
            for v,(which,at) in enumerate([(early,0),(late,when)]):
                require(len(which)==len(A))
                ref = values[which[6]]
                require(ref[12]==0 and values[which[2]][7]==cap-left)
                for k,idx in enumerate(which):
                    row = values[idx]
                    here[v][k] += audit(row,cap-left,at)
                    require(row[7]<=cap and (k<5 or row[7]==cap))
                    invariant.add((sum(row[4:7]),*row[13:15]))
                    t,count,gain,lost = row[15:]
                    keys = bytes.fromhex(ledger[len(A)*v+k])
                    require(list(keys)==sorted(set(keys)) and all(x<160 for x in keys))
                    require(rare==sum(row[4:7]) and (row[12] or not keys))
                    uses = [sum(block[key] for key in keys) for block in records[at:]]
                    require(count==sum(uses) and t==next((at+1+j for j,n in enumerate(uses) if n),0))
                    require(row[0]-ref[0]==gain-lost and gain+lost<=count<=32*(20-at))
                    require((t==0)==(count==0) and (not t or at<t<=20))
                    require(row[12] or idx==which[6])
            require(len(invariant)==1 and early[6]==early[8]==early[10])
            require(early[7]==early[9]==early[11]==early[12])
            require(values[early[2]][:15]==values[late[2]][:15])
        for v in (0,1):
            totals[v].append(here[v])
    expected = {name:dict(cap=comparison(s,0,A),matched=comparison(s,5,A))
                for name,s in zip(('now','later'),totals,strict=True)}
    require(wire(expected)==wire(data['scores']))


def pool(data):
    header(data,B)
    require(data['schema']=='vw-gc-pool-1' and data['fields']==FIELDS)
    totals = []
    for i,(seed,pairs) in enumerate(data['starts']):
        require(seed==784+i and len(pairs)==8)
        design = distribution(seed)
        order = list(range(16))
        Random('GC-pool-'+str(seed)).shuffle(order)
        require([r[0] for p in pairs for r in p]==order)
        here = [0]*len(B)
        for group in pairs:
            require(len(group)==2)
            limit = sum(e[3]+e[4] for e in group)
            prices = [0]*len(B)
            for j,kind,at,first,left,rows in group:
                require((kind,at)==design[j] and 0<=first<=first+left<=6 and len(rows)==len(B))
                require(visits(seed,j,kind)[1]==sum(rows[0][4:7]))
                require(len(set((sum(r[4:7]),*r[13:]) for r in rows))==1 and rows[-1][12]==0)
                for k,row in enumerate(rows):
                    require(len(row)==15)
                    here[k] += audit(row,first,at)
                    prices[k] += row[7]
                    if k%2 or k==8:
                        require(row[7]==first+left)
                    elif row[7]==first+left:
                        require(row==rows[k+1])
            require(set(prices)=={limit})
        totals.append(here)
    require(wire(comparison(totals,0,B))==wire(data['comparison']))


def damage(check,data,paths):
    for path in paths:
        copy = deepcopy(data)
        current = copy
        for key in path[:-1]:
            current = current[key]
        old = current[path[-1]]
        current[path[-1]] = (old+'x' if type(old) is str else not old if type(old) is bool else old+1)
        try:
            check(copy)
        except (ValueError,IndexError):
            continue
        raise RuntimeError(f'missed alteration at {path}')
    return len(paths)


def main():
    def read(name):
        return json.loads((HERE/(name+'11gc.json')).read_bytes())
    raw,model,single,paired = map(read,('training','model','choice','pool'))
    training(raw,model)
    trace = read('trace')
    exam(single,trace)
    pool(paired)
    probes = damage(lambda r:training(r,model),raw,
                    [('stats',a,k,0,0) for a in ('teach','check','keep') for k in ('rhs','gram')]
                    + [('training',0,1),('training',511,6),('heads',1)])
    probes += damage(lambda m:training(raw,m),model,[('heads',0),('heads',1)])
    probes += damage(lambda d:exam(d,trace),single,[('starts',0,1,0,6,0,i) for i in (0,1,2,7,11,15,16,17,18)]
                     + [('starts',2,1,10,i) for i in (0,1,2,3)]+[('scores',v,k,'passed')
                       for v in ('now','later') for k in ('cap','matched')])
    probes += damage(pool,paired,[('starts',1,1,1,0,k) for k in range(5)]
                     + [('starts',10,1,4,0,5,0,j) for j in (0,1,2,7,11)]+[('comparison','passed')])
    probes += damage(lambda t:exam(single,t),trace,[('rows',0),('schema',)])
    print('GC OK, 768 paid paths, 512 paired cases, 256 joint budgets, rejected',probes)


if __name__=='__main__':
    main()
