"""Cross-task transfer under a budget. Separate simulator, policy and application."""
from collections import Counter
from dataclasses import replace
import json
from pathlib import Path
from random import Random
import subprocess
import sys
import tempfile

from vibeweights import cross11go as go, fused11gm as gm
from vibeweights.assess11fa import encode, pin
from vibeweights.specialists11gh import Team
if __package__:
    from . import syllabus11gk as gk
else:
    import syllabus11gk as gk

gg,ft = gk.gg,gk.ft
WORDS = gg.WORDS
WORLDS = ('shared','conflict','independent')
ARMS = ('select','local','smooth','team','equal','foreign','gap')
TRAIN = range(30000,30192)
EXAM = range(30192,30320)
REPEAT = range(30320,30576)
GK = 'ee6770b08532c6ebaca6beb96643f643dc8412e66446b1e45e167d10dce3d1ed'


def models():
    file = Path(__file__).resolve().parents[1]/'docs/evidence/pt11/social11gf/syllabus11gk.json'
    raw = file.read_bytes()
    ft.require(pin(raw)==GK,'unexpected GK weights')
    return gk.reference(),json.loads(raw)['model']


def student(host,seed,head,policy):
    _,initial,demand = gk.schedule(seed,True)
    school = ft.bind(host,['go',seed])
    lessons = ()
    visits = Counter()
    for i in range(14):
        w = initial[i] if i<6 else gk.gk.choose(policy,head,lessons,demand)
        lessons += (gg.paid(school,seed,'both',w,visits[w],i),)
        visits[w] += 1
    scores = [gg.gg.scores(head,lessons,w) for w in WORDS]
    local = go.expert('self','home',tuple(x['learned'] for x in scores))
    return demand,tuple(visits[w] for w in WORDS),local,tuple(x['smooth'] for x in scores)


def donor(host,seed,world,index,head,cache):
    # Shift the latent demand, never a delivered weight or a student's target.
    base = 100000+3*seed+index
    school = ft.bind(host,['supplier',base,world])
    records = []
    bad = Random(f'go-bad-{seed}').choice(WORDS)
    for i,w in enumerate(WORDS*6):
        prior = Random(f'gg2-need-{base}-{w}').randrange(2)
        hot = Random(f'gg2-need-{seed}-{w}').randrange(2)
        shift = world!='independent' and prior!=(hot^(world=='conflict' and w==bad))
        key = base,i,shift
        if key not in cache:
            c = gg.scene(base,w,i//4,i,'both')
            if shift:
                c = replace(c,hot=1-c.hot,sizes=c.sizes[::-1])
            action = gg.question(base,w,i//4)
            _,visible = gg.apply(school,gg.roles(base)[c.anchor],c,action,False)
            cache[key] = (w,action,visible)
        records.append(cache[key])
    return go.expert(f's{index}',f'o{index}',tuple(gg.gg.score(head,records,w) for w in WORDS))


def students(copies,seed,model):
    demand,counts,local,smooth = student(copies[seed%2],seed,*model)
    cache = {}
    for world in WORLDS:
        experts = [donor(copies[(100000+3*seed+i)%2],seed,world,i,model[0],cache)
                   for i in range(3)]
        experts.append(replace(experts[0],source='copy'))
        r = go.Receiver(WORDS,counts,Team.build('recipient',experts,local))
        yield world,r,smooth,demand


def cases(seed,demand):
    visits = Counter()
    for i,w in enumerate(gk.order(demand)):
        yield w,gg.scene(seed,w,visits[w],i,'both',True)
        visits[w] += 1


def samples(copies,model,seeds):
    for seed in seeds:
        for world,r,_,demand in students(copies,seed,model):
            host = ft.bind(copies[seed%2],['go-explore',seed,world])
            rng = Random(f'go-probe-{seed}-{world}')
            x = dict(r.inputs())
            shared = r.views()[1]
            for w,c in cases(seed,demand):
                a = rng.randrange(2)
                _,visible = gg.apply(host,gg.roles(seed)[c.anchor],c,gg.ACTIONS[a],True)
                i = WORDS.index(w)
                if i in x:
                    yield x[i],a==int(shared[i]<0),visible


def choices(receiver,smooth,weights):
    r = receiver
    own,shared,total,equal = r.views()
    chosen,imports = r.select(weights)
    gap = tuple(v if n else b for v,n,b in zip(own,r.counts,total,strict=True))
    heads = [chosen]+[go.project(v,WORDS) for v in (own,smooth,shared,equal,total,gap)]
    remaining = r.team
    for e in r.team.experts:
        remaining = remaining.remove_source(e.source)
    restored = replace(r,team=remaining)
    ft.require(restored.select(weights)==(heads[1],()),'withdrawal changed local weights')
    return heads,imports


WORKER = """
import json,sys
sys.path.insert(0,'.')
from fused11gm import Head
reply = []
for raw,digest,order in json.load(sys.stdin):
    h = Head.restore(raw.encode(),digest)
    reply.append(h.solve([(w,(1,)) for w in order]))
if 'numpy' in sys.modules or any('vibeweights' in k for k in sys.modules):
    raise ValueError('unexpected inference dependency')
print(json.dumps(reply))
"""


def isolated(jobs):
    # Only the standard-library application class is present in this directory.
    with tempfile.TemporaryDirectory() as d:
        Path(d,'fused11gm.py').write_bytes(Path(gm.__file__).read_bytes())
        result = subprocess.check_output([sys.executable,'-I','-S','-B','-W','error','-c',WORKER],
                                         input=encode(jobs),cwd=d,timeout=90)
    return json.loads(result)


def validate(plans,n):
    if (type(plans) is not list or len(plans)!=n or
            any(type(plan) is not list or len(plan)!=8 or
                any(type(a) is not int or a not in (0,1) for a in plan) for plan in plans)):
        raise ValueError('expected eight binary decisions for each head')
    return plans


def measured(host,seed,demand,plans):
    validate(plans,len(ARMS))
    if type(demand) is not tuple or any(type(n) is not int for n in demand) or sorted(demand)!=[1,1,2,4]:
        raise ValueError('invalid demand')
    for plan in plans:
        order = gk.order(demand)
        chosen = dict(zip(order,plan,strict=True))
        if plan!=[chosen[w] for w in order]:
            raise ValueError('inconsistent repeated decision')
    school = ft.bind(host,['go-test',seed])
    cache = {}
    outputs = []
    for plan in plans:
        hits = []
        for j,((w,c),action) in enumerate(zip(cases(seed,demand),plan,strict=True)):
            if (j,action) not in cache:
                cache[j,action] = gg.apply(school,gg.roles(seed)[c.anchor],c,gg.ACTIONS[action],True)[0]
            hits.append(cache[j,action])
        outputs.append(hits)
    rows = []
    for hist,a in zip(outputs,plans,strict=True):
        changed = [j for j in range(len(a)) if a[j]!=plans[1][j]]
        rows.append([sum(k<<j for j,k in enumerate(a)),sum(hist),len(changed),
                     sum(hist[j] for j in changed),sum(outputs[1][j] for j in changed)])
    return rows


def summary(rows):
    results = {}
    for world in WORLDS:
        items = [r[-1] for r in rows if r[1]==world]
        groups = {}
        for i,name in enumerate(ARMS):
            d = [row[0][1]-row[i][1] for row in items]
            groups[name] = [*map(sum,zip(*(r[i][1:] for r in items),strict=True)),
                            sum(d),sum(v>0 for v in d),sum(v<0 for v in d)]
        results[world] = groups
    ok = all(results['shared'][k][4]>0 and results['shared'][k][5]>results['shared'][k][6]
             for k in ARMS[1:]) and all(results[w]['local'][4]>=0 for w in WORLDS[1:])
    return results,ok


def run(train=TRAIN,test=EXAM,*,repeat=False):
    if type(repeat) is not bool:
        raise ValueError('invalid split')
    train,test = gg.validate(train,TRAIN),gg.validate(test,REPEAT if repeat else EXAM)
    model = models()
    copies = gg.hosts()
    before = [gg.fz.protected(h) for h in copies]
    data = list(samples(copies,model,train))
    weights = go.fit(data)
    if repeat and (weights!=(-738521,303706,110400,17515,47430,581600,317765,686138,0,-151680)
                   or pin(encode(data))!='83c50d534ae11764cf12fa2f2ebc4a80f7e3a77b05756d8529b44a6c2f81b63b'):
        raise ArithmeticError('different learning record')
    ft.require(before==[gg.fz.protected(h) for h in copies],'changed parent during instruction')
    copies = gg.hosts()
    rows,jobs,expected = [],[],[]
    for seed in test:
        for world,r,smooth,demand in students(copies,seed,model):
            heads,imports = choices(r,smooth,weights)
            rows.append([seed,world,demand,r.counts,imports])
            order = gk.order(demand)
            for head in heads:
                raw = head.pack()
                jobs.append((raw.decode(),pin(raw),order))
                expected.append(list(head.solve([(w,(1,)) for w in order])))
    actions = validate(isolated(jobs),len(jobs))
    alone = validate(isolated(jobs[::len(ARMS)]),len(rows))
    ft.require(actions==expected and alone==expected[::len(ARMS)],
               'different or cross-arm application')
    for i,row in enumerate(rows):
        seed = row[0]
        row.append(measured(copies[seed%2],seed,row[2],actions[i*len(ARMS):(i+1)*len(ARMS)]))
    ft.require(before==[gg.fz.protected(h) for h in copies],'changed parent during application')
    stats,passed = summary(rows)
    return dict(schema='vw-go-1',published=0,gg2=gk.HEAD_ID,gk=GK,weights=weights,arms=ARMS,
                samples=len(data),training=pin(encode(data)),replay=pin(encode(actions)),
                costs=dict(local=28,foreign=144,exam=16),rows=rows,summary=stats,passed=passed)


if __name__=='__main__':
    if sys.argv[1:] not in ([],['--repeat']):
        raise SystemExit('optional --repeat')
    print(encode(run(test=REPEAT,repeat=True) if sys.argv[1:] else run()).decode())
