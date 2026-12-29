"""Recompute the six regressions and audit every selected FT response without project imports."""
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
from random import Random

ARMS = 'joint flex nowait blind short equal own matched local mean withdrawn'.split()
WORLDS = ['shared','conflict','independent','absent']
FILE = Path(__file__).with_name('classroom11hb.json')


def check(ok, label='HB'):
    if not ok:
        raise ValueError(f'inconsistent {label} evidence')


def raw(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()


def cap(group,t):
    high = Random('hb-budget-'+str(1000+group)).randrange(2)
    return 8 if high != (t//2==1) else 4


def solve(sample):
    """Build the normal equations from integer rows, then solve with rational arithmetic."""
    cols = list(zip(*(x+[100*y] for x,y in sample),strict=True))
    a = []
    for i,c in enumerate(cols[:-1]):
        row = [sum(x*y for x,y in zip(c,b,strict=True)) for b in cols]
        row[i] += 320000
        a.append(list(map(Fraction,row)))
    for i,row in enumerate(a):
        row[:] = [x/row[i] for x in row]
        for j in range(i+1,12):
            a[j] = [x-a[j][i]*y for x,y in zip(a[j],row,strict=True)]
    result = []
    for row in reversed(a):
        result.insert(0,row[-1]-sum(x*y for x,y in zip(row[12-len(result):12],result,strict=True)))
    return list(map(round,result))


def calibration(data):
    memories = ('adaptive','blind','short')
    groups = {m:[[],[]] for m in memories}
    for k,((offers,draw,r),[late,unused]) in zip(range(576),data['training'],strict=True):
        n,t = divmod(k,3)
        limit = cap(n//4,2*t)//4
        check(len(offers) in (1,2) and type(draw) is int and
              draw==Random(f'hb-choice-{n}-{2*t}').randrange(len(offers)+1),'draw')
        check(all(type(x) is int and x>=0 for x in (late,unused,r))
              and r<=80 and late+unused==limit*int(draw==0),'training cost')
        for i,(prior,features) in enumerate(offers):
            check(type(prior) is int and len(features)==3)
            for x,m in zip(features,memories,strict=True):
                check(len(x)==12 and x[:2]==[100,100*(limit-1)] and x[2] in (25,50,100)
                      and x[3]==round(Fraction(prior,10000))
                      and x[4]==round(Fraction(offers[0][0],10000))
                      and all(type(z) is int for z in x))
                target = {i:-1,i+1:1}.get(draw,0)*(r-20)*1000000*(1+len(offers))
                groups[m][i].append((x,target-prior+(offers[0][0] if i else 0)))
    check(data['models']=={m:[solve(s) for s in terms] for m,terms in groups.items()},'regression')


def bits(row):
    return sum(int(x)<<i for i,x in enumerate(row))


def trust(history,arm):
    def rates(rows):
        total = [0,0,0]
        success = [0,0,0]
        for period in rows:
            for seen,good,match in period:
                total[0] += 1
                success[0] += seen
                if seen and match is not None:
                    total[1+match] += 1
                    success[1+match] += good
        return [Fraction(a+1,b+2) for a,b in zip(success,total,strict=True)]
    def error(p,period):
        return sum((p[0]-seen)**2+((p[1+match]-good)**2 if seen and match is not None else 0)
                   for seen,good,match in period)
    regret = [error(rates(history[max(0,t-depth):t]),history[t])
              for t in range(max(0,len(history)-2),len(history)) for depth in (2,6)]
    short = arm=='short' or sum(regret[::2])<sum(regret[1::2])
    return [round(100*rates(history[-2:] if short else history)[2]),int(short)]


def environment(n,t,seed,world,demand,q,seen,vote,cells,transfer):
    check(seed==38512+6*n+t)
    origin = Random(f'hb-source-{1292+n//4}').sample(range(4),4)[n%4]
    check(world==WORLDS[(origin+t//(2 if transfer else 3))%4])
    check(q==dict(shared=4,conflict=4,independent=2,absent=3)[world])
    check((vote is None)==(world=='absent'))
    check(vote is None or type(vote) is int and 0<=vote<256)
    d = Random(f'hb-demand-{n}').sample((1,1,2,4),4)
    for k in range(t):
        a,b = d.index(4),Random(f'hb-shift-{n}-{k}').choice([i for i,v in enumerate(d) if v==1])
        d[a],d[b] = 1,4
    check(d==demand and len(cells)==2 and all(len(s)==8 for s in cells))
    flags = []
    for j in range(8):
        rng = Random(f'hb-use-{seed}-{j}')
        flags.append(rng.randrange(5)<(2 if world=='conflict' else 4))
        for a,s in enumerate(cells):
            true = rng.randrange(5)<(q if vote is not None and (vote>>j)&1==a else 3)
            check(s[j]=='-' or s[j] in ('12345' if true else '0'),'FT validity')
    check(bits(flags)==seen,'receipt flags')


def summarize(rows,split,full,alone):
    totals = [[0]*12 for _ in ARMS]
    by_group = [[0]*len(ARMS) for _ in range(24)]
    effects = []
    for k,(name,group,t,amount,desks) in zip(range(144),rows,strict=True):
        offset = 48 if split=='exam' else 72
        check(name==split and (group,t)==divmod(k,6) and amount==cap(offset+group,t),'order')
        if not t:
            histories = [[[] for _ in ARMS] for _ in range(4)]
            base = [None]*4
        if not t%2:
            spent = [0]*len(ARMS)
            equal = [0]*4
        plans = []
        for i,(seed,world,d,q,seen,vote,cells,arms) in zip(range(4),desks,strict=True):
            environment(4*(offset+group)+i,t,seed,world,d,q,seen,vote,cells,split=='transfer')
            check(arms[0][:4]==arms[9][:4]==arms[10][:4] and arms[0][2]==arms[7][2],'paired purchase')
            if arms[0][3]!=-1:
                effects.append(arms[0][5]-arms[10][5])
            equal[i] += arms[5][2]
            check(equal[i]<=amount//4,'equal share')
            ref = arms[8][4]
            order = [w for w,count in enumerate(d) for _ in range(count)]
            if not t:
                base[i] = {w:(ref>>j)&1 for j,w in enumerate(order)}
            check(ref==bits(base[i][w] for w in order),'unchanged local')
            plans.append([])
            for a,(arm,entry) in enumerate(zip(ARMS,arms,strict=True)):
                kind,index,price,slot,b,right,estimate,short = entry
                check(all(type(x) is int for x in entry) and 0<=b<256 and 0<=kind<=4)
                check(price==[0,1,2,1,2][kind] and (index==-1 if kind==0 else index in range(4)))
                check(slot in ({index,-1} if kind==4 else {index} if kind==3 else {-1}))
                check(kind<=2 or vote is not None and arm not in ('local','own','matched'))
                check(arm!='local' or not kind)
                spent[a] += price
                check(spent[a]<=amount,'budget')
                history = histories[i][a]
                check(trust(history,arm)==[estimate,short],'prior estimate')
                # The two paired views read the same joint history.
                original = arms[0][4] if a in (9,10) else b
                history.append([(bool(seen>>j&1) or arm=='blind',
                                 bool(seen>>j&1) and cells[(original>>j)&1][j]!='0',
                                 None if vote is None else not ((original^vote)>>j&1)) for j in range(8)])
                answers = [(b>>j)&1 for j in range(8)]
                plans[i].append(answers)
                check(len(set(zip(order,answers)))==4,'inconsistent word')
                if slot!=-1 and a<9:
                    check(all(w!=slot or answers[j]==(vote>>j)&1 for j,w in enumerate(order)))
                hits = [int(cells[z][j]) for j,z in enumerate(answers)]
                check(sum(hits)==right,'paid results')
                local = [int(cells[base[i][w]][j]) for j,w in enumerate(order)]
                same = sum(v for j,v in enumerate(hits) if answers[j]==base[i][order[j]])
                rare = sum(v for w,v in zip(order,hits,strict=True) if d[w]==1)
                sq = (estimate-20*q)**2 if vote is not None and t>=(3 if split=='exam' else 2) else 0
                row = [right,price,int(not kind),int(slot!=-1),int(kind==4 and slot==-1),
                       rare,same,sum(local)-same,right-same,(ref^b).bit_count(),short,sq]
                by_group[group][a] += right
                totals[a] = [u+v for u,v in zip(totals[a],row,strict=True)]
            for j in range(8):
                check({p[j] for p in plans[i]}=={a for a in range(2) if cells[a][j]!='-'})
        alone.extend(p[0] for p in plans)
        full.extend(p[a] for p in plans for a in (0,9,10))
        full.extend(p[a] for a in range(1,9) for p in plans)
    def pair(a,b):
        ds = [row[a]-row[b] for row in by_group]
        return [sum(ds),sum(x>0 for x in ds),sum(x<0 for x in ds),sum(sorted(ds)[:22]),min(ds),max(ds)]
    def ok(delta):
        return delta[0]>0 and delta[1]>delta[2]
    base = {ARMS[b]:pair(1,b) for b in (6,8)}
    deltas = {ARMS[b]:pair(0,b) for b in range(1,11)}
    flags = {'HB':all(ok(d) for d in base.values()),
             'HF':ok(pair(0,1)) and ok(pair(0,2)),
             'HJ':ok(pair(0,3)) and ok(pair(0,4)) and totals[0][5]>=totals[4][5],
             'HN':all(ok(pair(0,b)) for b in (1,5,6,7,8,9)) and pair(0,1)[3]>0 and pair(0,5)[3]>0}
    imports = [sum(effects),sum(x>0 for x in effects),sum(x<0 for x in effects),
               sum(x for x in effects if x>0),-sum(x for x in effects if x<0)]
    return dict(totals=totals,baseline=base,group_deltas=deltas,imports=imports,targets=flags)


def verify(data):
    check(data['schema']=='vw-classroom-1' and data['arms']==ARMS and data['published']==0
          and data['development'] is False and data['kinds']=='skip one teach import check'.split())
    calibration(data)
    full,alone = [],[]
    for i,split in enumerate(('exam','transfer')):
        summary = summarize(data['rows'][144*i:144*i+144],split,full,alone)
        check(raw(summary)==raw(data['summary'][split]),'summary')
    check(len(data['rows'])==288 and data['replay']==sha256(raw(full)).hexdigest()
          and data['isolated']==sha256(raw(alone)).hexdigest(),'replay')
    check(data['passed'] is all(r['targets'][k] for r in data['summary'].values() for k in ('HF','HJ','HN')))


def forgone(rows,split):
    """Exploratory paired contrast. Equal own teaching and no carried overlay."""
    histories = {}
    groups = {k:[] for k in ('paired','skip_import','skip_check','skip_local','lesson_foreign')}
    for name,g,t,_,desks in rows:
        if name!=split:
            continue
        for i,desk in enumerate(desks):
            a,b = desk[-1][:2]
            left,right = histories.setdefault((g,i),([],[]))
            if t%2==0 and left==right:
                gap = a[5]-b[5]
                groups['paired'].append(gap)
                if a[0]==0 and b[0]:
                    key = {3:'skip_import',4:'skip_check'}.get(b[0],'skip_local')
                    groups[key].append(gap)
                if a[0] in (1,2) and b[0] in (3,4):
                    groups['lesson_foreign'].append(gap)
            for entry,h in ((a,left),(b,right)):
                if entry[0] in (1,2,4):
                    h.append((t,entry[1],entry[0]==2))
    return {k:[len(l),sum(l),sum(x>0 for x in l),sum(x<0 for x in l),
               sum(max(0,x) for x in l),sum(max(0,-x) for x in l)] for k,l in groups.items()}


if __name__=='__main__':
    source = FILE.read_bytes()
    report = json.loads(source)
    check(source==raw(report)+b'\n','canonical')
    verify(report)
    for split in ('exam','transfer'):
        print(split,forgone(report['rows'],split))
    print('HB HF HJ HN HR OK',len(report['training']),len(report['rows']),report['passed'])
