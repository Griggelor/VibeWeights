"""PT11LX. Paired feedback replay. Only a queried lesson may influence the route."""
import json
from pathlib import Path
import report

HERE = Path(__file__).resolve().parent
FIXED = ('own','latest','both','calibrated','evidence','majority')
DURATIONS = tuple('until'+str(i) for i in range(11))
ROUTES = ('probe','always','stop','strict')


def schedule(method, route, delay, price, read):
    if route not in ROUTES or delay not in (0,2,None) or price not in (1,4):
        raise ValueError('unknown experiment')
    pending = {}
    balance = 0
    stopped = False
    for t in range(11):
        # The feedback reader is invoked only on maturity, never for the final exam.
        if t in pending:
            repairs, harms = read(pending.pop(t),method)
            balance += repairs - price*harms
            stopped |= route=='stop' and balance<0
        use = balance>0 if route=='strict' else balance>=0
        use = use and not stopped and method!='own'
        paired = (t<10 and not stopped and method!='own' and
                  (use or route in ('always','strict') or (route=='probe' and t%3==0)))
        if paired and delay is not None:
            pending[t+delay+1] = t
        yield method if use else 'own', int(paired)*12


def replay(rows,key,delay,price):
    view = []
    cost = dict.fromkeys(ROUTES,0)
    for i in range(0,len(rows),11):
        block = rows[i:i+11]
        method = block[0]['choice'][key]
        def read(j,name):
            return block[j]['arms'][name]['later'][1:]
        paths = {k:list(schedule(method,k,delay,price,read)) for k in ROUTES}
        for t,r in enumerate(block):
            decision = r['choice'].copy()
            for k,seq in paths.items():
                decision[k],extra = seq[t]
                cost[k] += extra
            for n,k in enumerate(DURATIONS):
                decision[k] = method if t<n or n==10 else 'own'
            view.append(dict(r,choice=decision))
    return view,cost


def study():
    rows = report.audit(json.loads((HERE/'lv.json').read_bytes()),'lv')
    for key,price in (('learn',1),('safe',4)):
        for delay in (0,2,None):
            view,cost = replay(rows,key,delay,price)
            result = dict(key=key,delay=delay,extra=cost)
            for phase in ('later','fixed'):
                def score(k,control='own',mode='combined'):
                    return report.metrics(view,mode,k,phase,price,control)
                refs = (*FIXED,key,*DURATIONS)
                result[phase] = dict(
                    controls={k:score(k)['score'] for k in refs},
                    routes={k:score(k) for k in ROUTES},
                    foreign={k:score(k,mode='none')['score'] for k in (*ROUTES,key)},
                    paired={k:score('probe',k) for k in (*refs,*ROUTES[1:])})
            yield result


if __name__ == '__main__':
    print(json.dumps(list(study()),sort_keys=True,indent=1))
