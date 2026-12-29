"""Reconstruct deadlines, group payments and paired contrasts from the GG rows."""
from hashlib import sha256
import json
from pathlib import Path
from random import Random

ARMS = 'joint static blind myopic fk_fy fk_risk list'.split()
FIELDS = ('right wrong open lost rare_right rare_wrong rare_open paid missing '
          'own teach delayed changed before_right before_wrong').split()
PIN = '6759d487c58222b5813271db4efbe355c9ead7cd63eaa42ffccd34b8dd04672a'


def check(ok):
    if not ok:
        raise ValueError('inconsistent GG record')


def net(row,price=4):
    return row[0]-price*row[1]


def verify(data,start=816):
    check(data['schema']=='vw-horizon-1' and data['published']==0 and data['fields']==FIELDS
          and data['arms']==ARMS and len(data['starts'])==32)
    pairs = {a:[] for a in ARMS[1:]}
    for s,(seed,groups) in enumerate(data['starts'],start):
        check(type(seed) is int and s==seed and list(map(len,groups))==[1,1,2,4,8])
        indices = list(range(16))
        kinds = 'stable small brief repeat'.split()*4
        Random('GG-groups-'+str(s)).shuffle(indices)
        Random('GC-layout-'+str(s)).shuffle(kinds)
        totals = [0]*len(ARMS)
        for group in groups:
            budget = [0,0]
            spent = [[0,0] for _ in ARMS]
            for j,kind,t,a,b,x,y,rows in group:
                rng = Random(f'GG-time-{s}-{j}')
                check(j==indices.pop(0) and kind==kinds[j] and
                      [t,a,b]==[rng.choice((2,6,12,17)),rng.randrange(3),rng.randrange(3)]
                      and len(rows)==len(ARMS) and all(type(z) is int and z>=0 for z in (j,t,a,b,x,y)))
                budget[0] += x
                budget[1] += y
                check(rows[-1][7]==x+y and rows[-1][11:13]==[y,0])
                for i,r in enumerate(rows):
                    check(len(r)==len(FIELDS) and all(type(z) is int and z>=0 for z in r))
                    check(sum(r[:3])==640 and 0<=r[3]<=r[13] and sum(r[13:])<=640
                          and r[7]>=max(r[8]+r[10],r[9]+2*r[10],r[11]) and r[12]<=1
                          and r[13:]==rows[0][13:] and sum(r[4:7])==sum(rows[0][4:7])
                          and all(r[k+4]<=r[k] for k in range(3)))
                    if i>=4:
                        check(r[7]-r[11]==x)
                    if i==1:
                        check(r[7]-r[11]==rows[0][7]-rows[0][11])
                    spent[i][0] += r[7]-r[11]
                    spent[i][1] += r[11]
                    totals[i] += net(r)
            check(all(v==budget for v in spent))
        for name,value in zip(ARMS[1:],totals[1:],strict=True):
            pairs[name].append(totals[0]-value)
    stats = {a:[sum(v),sum(sorted(v)[:-2]),sum(z>0 for z in v),sum(z<0 for z in v)]
             for a,v in pairs.items()}
    passed = all(d>0 and trim>0 and wins>losses for d,trim,wins,losses in stats.values())
    check(data['comparison']==dict(passed=passed,results=stats))


def study(name,pin,start):
    raw = Path(__file__).with_name(name+'.json').read_bytes()
    check(sha256(raw).hexdigest()==pin)
    data = json.loads(raw)
    verify(data,start)
    blocks = [g for _,groups in data['starts'] for g in groups]
    for i,arm in enumerate(ARMS):
        rows = [r[-1][i] for g in blocks for r in g]
        overall = list(map(sum,zip(*rows,strict=True)))
        effects = [sum(net(r[-1][0])-net(r[-1][i]) for g in blocks if len(g)==n for r in g)
                   for n in (1,2,4,8)]
        print(arm,overall,[net(overall,p) for p in (2,4,8)],effects)
    for a in range(2,len(ARMS)):
        paired = [sum(net(r[-1][1])-net(r[-1][a]) for g in groups for r in g)
                  for _,groups in data['starts']]
        print('static vs',ARMS[a],sum(paired),sum(sorted(paired)[:-2]),
              sum(z>0 for z in paired),sum(z<0 for z in paired))
    gap = [-sum(net(r[-1][0])-net(r[-1][1]) for g in groups for r in g)
           for _,groups in data['starts']]
    print(name,'static vs joint',sum(gap),sum(sorted(gap)[:-2]),
          sum(z>0 for z in gap),sum(z<0 for z in gap),'OK')


if __name__=='__main__':
    study('horizon11gg',PIN,816)
    study('repeat11gg','5a9c1d69bd89bcd69e55c81f796f6120aeefd26314162d473a5b5cc963933a1c',848)
