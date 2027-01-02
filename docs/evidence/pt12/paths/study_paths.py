"""One causal question stream per learner. All scoring is outside the learner."""
from collections import Counter
import json
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'choice'))
import compare as old
import rival
from vibeweights import paths12 as p, growth12 as g

DEV = ('switch','tree','fresh','confirm')
ZERO = (0,)*len(p.FEATURES)
HOSTS = old.HOSTS


def dataset(name):
    if name in DEV:
        return old.panel(name)
    if name!='new':
        raise ValueError('unknown study')
    import panel
    import panel_judge
    expected = json.loads((ROOT/'captures.json').read_bytes())
    hosts = {}
    for k in HOSTS:
        raw = (ROOT/(k+'.json')).read_bytes().replace(b'\r\n',b'\n')
        record = json.loads(raw)
        if (g.sha256(raw).hexdigest()!=expected[k] or record['name']!=k
                or record['questions']!=panel.signature() or len(record['deltas'])!=288
                or record['meta']['sha256']!=old.s.read(k)['meta']['sha256']):
            raise ValueError('unverified capture')
        hosts[k] = record
    return panel.split(),hosts,panel_judge.truth


def tasks(name):
    (tr,extra,exam),hosts,judge = dataset(name)
    if list(map(len,(tr,extra,exam)))!=[24,8,32] or len(set(tr+extra+exam))!=64:
        raise ValueError('invalid split')
    for i in range(len(hosts[HOSTS[0]]['deltas'])//24):
        lines = [hosts[k]['deltas'][24*i:24*i+24] for k in HOSTS]
        yield tr,extra,lines,lambda x,i=i:judge(i,x),exam


def course(tr,extra,lines,judge,params=ZERO,*,steps=12,mode='normal'):
    obj = p.Paths(tr,extra,lines,params)
    asked = []
    states = []
    error = None
    for step in range(1,steps+1):
        next_pair = obj.issue()
        if next_pair:
            token,x = next_pair
            if x not in tr+extra or x in asked:
                raise ValueError('bad probe')
            asked.append(x)
            y = judge(x)
            if step==5 and mode in ('delayed','missing','corrected','wrong'):
                error = token,y
                if mode in ('corrected','wrong'):
                    obj.reply(token,1-y)
            else:
                obj.reply(token,y)
        if step==7 and error and mode in ('delayed','corrected'):
            obj = p.Paths.load(obj.dump(),tr,extra,params)
            obj.reply(*error,revision=1 if mode=='delayed' else 2)
        states.append(obj.decision())
    if mode in ('delayed','corrected'):
        # Re-evaluate the exact questions asked. Different future probes in
        # the uninterrupted control are allowed and scored separately.
        clean = p.Paths(tr,extra,lines,params)
        for _,x,y,_ in obj.history:
            j = clean.keys.index(x)
            if y!=judge(x):
                raise ValueError('missing correction')
            clean._events.append((j,y,1))
        if clean.decision()!=obj.decision():
            raise ValueError('correction replay diverged')
    return states,asked


def examples(name,horizon):
    """Delayed training targets use only the 32 development lesson inputs."""
    rows = []
    for tr,extra,lines,judge,_ in tasks(name):
        run,asked = course(tr,extra,lines,judge)
        for turn in range(5,10):
            later = run[turn:turn+1+horizon]
            if any(not state.heads for state in later):
                continue
            remaining = [x for x in tr+extra if x not in asked[:turn+1+horizon]]
            correct = np.array([judge(x) for x in remaining])
            start = np.array([g.infer(run[3].head,x) for x in remaining])==correct
            utility = []
            for state in later:
                hits = np.array([[g.infer(h,x) for x in remaining] for h in state.heads])==correct
                utility.append((hits-.25*(~hits & start)).mean(axis=1))
            X = np.array(run[turn].features)
            y = np.mean(utility,axis=0)
            rows.append((X-X.mean(axis=0),y-y.mean()))
    return rows


def fit(rows,penalty=1.):
    X = np.vstack([x for x,_ in rows])
    y = np.concatenate([y for _,y in rows])
    w = np.linalg.solve(X.T@X+penalty*np.eye(X.shape[1]),X.T@y)
    return [round(float(v),9) for v in w]


def train():
    rows = {name:examples(name,2) for name in DEV}
    now = {name:examples(name,0) for name in DEV}
    return {held:dict(long=fit([row for n in DEV if n!=held for row in rows[n]]),
                      short=fit([row for n in DEV if n!=held for row in now[n]]))
            for held in (*DEV,'new')}


def measure(name,params):
    pairs = list(tasks(name))
    cells = {}
    experiments = {}
    traces = []
    def add(mode,heads,reads,bits):
        ids = []
        for h in heads:
            ident = g.digest(h)
            cells[ident] = h
            ids.append(ident)
        experiments.setdefault(mode,[]).append((ids,reads,bits))
    for tr,extra,lines,judge,exam in pairs:
        run,asked = course(tr,extra,lines,judge,params['long'])
        short,other = course(tr,extra,lines,judge,params['short'])
        if other!=asked or any(a.heads!=b.heads for a,b in zip(run,short,strict=True)):
            raise ValueError('unmatched horizon')
        add('short',[s.head for s in short],96,len(asked))
        fixed = max(range(len(run[3].heads)),key=lambda i:(run[3].features[i][5],-i))
        traces.append(dict(queries=asked,decisions=[r.winner for r in run],
                           paths=[list(r.credit) for r in run],
                           candidates=[[g.digest(h) for h in r.heads] for r in run]))
        add('parallel',[s.head for s in run],96,len(asked))
        for mode in ('lock','own_path','joint_path','recent','instant'):
            heads = []
            for s in run:
                if not s.heads:
                    heads.append(None)
                    continue
                route = dict(lock=fixed,own_path=0,joint_path=1,
                             recent=max(range(len(s.heads)),key=lambda i:s.credit[i]),
                             instant=max(range(len(s.heads)),key=lambda i:s.features[i][5]))[mode]
                heads.append(s.heads[route if s.count>4 else 0])
            add(mode,heads,96,len(asked))
        for mode in ('delayed','corrected','wrong','missing','local','shift'):
            offered = [] if mode=='local' else [v[5:]+v[:5] for v in lines] if mode=='shift' else lines
            trial,used = course(tr,extra,offered,judge,params['long'],mode=mode)
            add(mode,[s.head for s in trial],len(offered)*24,len(used))
        for mode in ('prior','joint','sequence','shop3','all','replace',*HOSTS):
            row = old.learn(tr,extra,dict(zip(HOSTS,lines,strict=True)),judge,mode,HOSTS)
            add(mode,[row['head']],row['reads'],row['bits'])
        reviewed = set()
        def oracle(x):
            if x in reviewed or x not in tr+extra or len(reviewed)>=8:
                raise ValueError('invalid control')
            reviewed.add(x)
            return judge(x)
        add('rival',[rival.learn(tr,extra,lines,oracle)],96,len(reviewed))
    # No training data or performance estimates in the inference process.
    cold = old.s.evaluate_later(cells,exam)
    result = {}
    for name2,group in experiments.items():
        total = Counter()
        tasks8 = []
        times = Counter()
        for i,(ids,reads,bits) in enumerate(group):
            y = [pairs[i][3](x) for x in exam]
            hits = [np.array(cold[ident])==y if cells[ident] else np.zeros(len(y),bool) for ident in ids]
            final = 7 if len(hits)>1 else 0
            tasks8.append(int(hits[final].sum()))
            total['right'] += tasks8[-1]
            total['blank'] += cold[ids[final]].count(None)
            total['reads'] += reads
            total['questions'] += min(8,bits)
            if len(hits)>1:
                total['late_questions'] += bits
                for j,flags in enumerate(hits,1):
                    times[j] += int(flags.sum())
                total['gain'] += int((hits[7]&~hits[3]).sum())
                total['loss'] += int((hits[3]&~hits[7]).sum())
                total['area'] += sum(int(f.sum()) for f in hits[4:8])
        result[name2] = dict(total,tasks=tasks8,curve=list(times.values()))
    print(name,[(k,r['right'],r.get('area')) for k,r in result.items()],flush=True)
    return dict(scores=result,traces=traces,models=[cells[ids[7]] for ids,_,_ in experiments['parallel']])


if __name__=='__main__':
    if sys.argv[1:] == ['train']:
        old.save(ROOT/'selector.json',train())
    else:
        selectors = json.loads((ROOT/'selector.json').read_bytes())
        for name in sys.argv[1:]:
            old.save(ROOT/(name+'.json'),measure(name,selectors[name]))
