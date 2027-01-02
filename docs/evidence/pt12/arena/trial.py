"""Causal trial. Only legal probes and frozen validation ballots receive labels."""
from collections import Counter
import json
from pathlib import Path
from random import Random
import shutil
import subprocess
import sys
import tempfile

import worlds
import rival
from vibeweights import arena12 as a, scope12 as s, intent12 as l, explore12 as e

ROOT = Path(__file__).resolve().parent
METHODS = ('base','n34','active','fixed','rival','random1','random2','random3',
           'single','no_joint','no_cross','sparse','noise','missing','flip')
SEEDS = dict(pilot=[3501],new=[3521,3533,3557,3571,3593])


def student():
    bank = list(l.load((ROOT.parent/'intent'/'vetted.json').read_bytes().strip())[0].values())
    if len(bank)!=16 or bank[1]!=e.seed()[1]:
        raise ValueError('wrong N26')
    return bank[1]


def pick(policy,state,limit,rng):
    hist,used = state.history,state.blocked
    if policy=='n34':
        return s.choose(limit,hist,used)
    if policy=='rival':
        return rival.choose((limit,limit),hist,used)
    if policy.startswith('random'):
        for _ in range(500):
            p = rng.randint(2,limit),rng.randint(2,limit)
            if a.legal(p,limit) and p not in used:
                return p
        raise ValueError('random exhaustion')
    return a.choose(limit,hist,used,focus=policy!='fixed')


def course(parent,inputs,oracle,method,*,timer=None):
    legacy = method=='n34'
    state = s.Apprentice(parent) if legacy else a.Arena(
        parent,joint=method not in ('single','no_joint'),cross=method not in ('single','no_cross'))
    clock = timer(method) if timer else a.Clock(sparse=method=='sparse')
    rng = Random(4710+int(method[-1]) if method.startswith('random') else 4710)
    seen = set()
    m = Counter()
    outputs = []
    def answer(p):
        if p in seen or not a.legal(p,clock.reach):
            raise ValueError(('invalid probe',p,method,clock.reach))
        seen.add(p)
        return oracle(p)
    for x in inputs:
        if not (min(x)>5 and all(v%4 for v in x)):
            raise ValueError('reserved request')
        if clock.observe(x) and method!='base':
            for _ in range(4):
                p = pick(method,state,clock.reach,rng)
                y = answer(p)
                m['calls'] += 1
                if method=='noise' and m['calls']%7==0:
                    y += 1+m['calls']%3
                state.offer(p,y)
            ballots = state.propose(clock.reach,**({'bounded':'cautious'} if legacy else {}))
            m['contests'] += int(not legacy and state.competitors>1)
            replies = []
            for token,p,value in ballots:
                bit = value==answer(p)
                m['checks'] += 1
                if m['checks']%5==0:
                    if method=='missing':
                        bit = None
                    if method=='flip':
                        bit = not bit
                replies.append((token,bit))
            for token,bit in reversed(replies):
                ok = state.reply(token,bit)
            if type(ok) is not bool:
                raise ValueError('unsettled trial')
            m['veto'] += int(not ok)
            if any(state.model.correction((i,j)) for i in (1,32) for j in (1,32)):
                raise ValueError('protected change')
        m["outside"] += int(max(x)>state.model.reach)
        outputs.append(state.model.predict(parent,x))
        if not legacy:
            genes = state.model.genes
            m['together'] += int(len(genes)==2 and max(x)<=state.model.reach and all(g.delta(x) for g in genes))
            m['joint_use'] += int(bool(genes and genes[0].mode=='joint' and state.model.correction(x)))
    if (m['checks']*2!=m['calls'] or m['calls']>24 or len(seen)!=m['calls']+m['checks']
            or method not in ('base','sparse') and m['calls']!=24):
        raise ValueError('budget mismatch')
    return outputs,json.loads(state.model.dump()),m


def detached(parent,models,inputs):
    code = """import json,sys
sys.path.insert(0,'.')
from vibeweights import arena12 as a, scope12 as s
parent,models,inputs = json.load(sys.stdin)
out = []
for raw,rows in zip(models,inputs,strict=True):
    model = (a if 'arena' in raw else s).Model.load(s.e.encode(raw),parent)
    if any(model.correction((i,j)) for i in range(1,33) for j in range(1,33)):
        raise ValueError('protected change')
    out.append([model.predict(parent,x) for x in rows])
print(json.dumps(out))
"""
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)/'vibeweights'
        path.mkdir()
        (path/'__init__.py').write_text('')
        for module in (a,s,e,e.splice12):
            shutil.copyfile(module.__file__,path/Path(module.__file__).name)
        p = subprocess.run([sys.executable,'-I','-S','-B','-W','error','-c',code],
                           cwd=work,input=e.encode([parent,models,inputs]),capture_output=True,timeout=120)
        if p.returncode:
            raise ValueError(p.stderr.decode()[-800:])
    return json.loads(p.stdout)


def measure(seed,methods=METHODS,*,timer=None):
    parent = student()
    records = []
    for case in worlds.cases(seed):
        exam = case.exam()
        if any(a.legal(x,4096) for x in exam) or set(exam)&set(case.live()):
            raise ValueError('overlap')
        for method in methods:
            outputs,model,m = course(parent,case.live(),case.value,method,timer=timer)
            records.append((case,method,m,model,outputs,exam))
    results = detached(parent,[r[3] for r in records],[r[5] for r in records])
    sums = {}
    for (case,method,m,_,live,exam),pred in zip(records,results,strict=True):
        for label,rows,answers in [('live',case.live(),live),('exam',exam,pred)]:
            for x,y in zip(rows,answers,strict=True):
                truth = case.value(x)
                m[label] += int(y!=truth)
                m[label+'_harm'] += int(y!=truth and truth==x[0]*x[1])
                m['protected'] += int(y!=truth and max(x)<=32)
        m['exact'] = int(not m['exam'])
        for key in ('total',case.kind):
            sums.setdefault(method,{}).setdefault(key,Counter()).update(m)
    return sums


def run(label):
    data = {}
    for seed in SEEDS[label]:
        data[seed] = measure(seed)
        print(seed,[(k,v['total']['live'],v['total']['exam']) for k,v in data[seed].items()],flush=True)
    raw = e.encode(data)+b'\n'
    path = ROOT/(label+'.json')
    if path.exists():
        if path.read_bytes().replace(b'\r\n',b'\n')!=raw:
            raise ValueError('replay differs')
    else:
        path.write_bytes(raw)
    for k in METHODS:
        t = Counter()
        for row in data.values():
            t.update(row[k]['total'])
        print(k,dict(t))


if __name__=='__main__':
    run(sys.argv[1])
