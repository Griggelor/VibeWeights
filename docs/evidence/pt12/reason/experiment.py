"""Learn from frozen host completions. No reference answer is exposed to either fitter."""
import base64
from collections import Counter
import itertools
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import exams
from lessons import lessons
from vibeweights import auxiliary12, discover12, induce12, reason12 as r

HERE = Path(__file__).resolve().parent
HOSTS = ('base','instruct','large')
OPS = ('A','B')


def read(name,root=HERE):
    raw = json.loads((root/(name+'.json')).read_bytes())
    repo = {'base':'Qwen/Qwen3-0.6B-Base','instruct':'Qwen/Qwen3-0.6B','large':'Qwen/Qwen3-1.7B'}
    if (raw['name'],raw['repo'],raw['sites'],raw['depth'])!=(name,repo[name],[14,24],28):
        raise ValueError('unexpected host')
    result = {op:{p:[] for p in ('step','audit','whole','compare')} for op in OPS}
    for (op,key,_),row in zip(lessons(),raw['rows'],strict=True):
        if (row['domain'],row['subject'])!=(op,key):
            raise ValueError('prompt order')
        part,*data = key.split('/')
        features = [i-127 for i in base64.b64decode(row['features'],validate=True)]
        if len(features)!=192 or 128 in features:
            raise ValueError('invalid projections')
        answer = row['answer']
        if not discover12._canonical(answer) or (part in ('step','audit') and len(answer)>3):
            answer = None
        result[op][part].append((tuple(data),answer,features))
    return result


def whole(samples,mode='full'):
    rows = [(a,b,y) for (a,b),y,_ in samples if y is not None]
    if mode=='shift' and rows:
        rows = [(a,b,rows[i-1][2]) for i,(a,b,_) in enumerate(rows)]
    cell = discover12.learn(rows,feedback=mode!='off')
    return cell if cell['program'] else None


def local(samples):
    data = [(tuple(map(int,x)),int(y),h) for x,y,h in samples if y is not None]
    if not data:
        return None
    xs,ys,_ = zip(*data)
    return dict(linear=list(induce12.fit(xs,ys)))


def cold(cells,questions):
    """Cold process receives unlabelled pairs, cell parameters and generic reader only."""
    script = """from pathlib import Path
import sys,json
sys.path.insert(0,str(Path.cwd()))
from vibeweights.reason12 import predict
cells,pairs=json.load(sys.stdin)
out=[[predict(cell,*q) for q in pairs] for cell in cells]
if any(k in sys.modules for k in ('numpy','torch','exams','lessons','transformers')):
    raise ValueError('bad dependency')
print(json.dumps(out))"""
    with tempfile.TemporaryDirectory() as root:
        dest = Path(root)/'vibeweights'
        dest.mkdir()
        (dest/'__init__.py').write_text('')
        for m in (r,discover12):
            shutil.copyfile(m.__file__,dest/Path(m.__file__).name)
        p = subprocess.run([sys.executable,'-I','-S','-B','-W','error','-c',script],cwd=root,
                input=r.encode([cells,questions]),capture_output=True,timeout=60,check=True)
    return json.loads(p.stdout)


def measure(answers,exam):
    sizes = Counter(max(len(a),len(b)) for _,_,a,b,_ in exam)
    if (sizes!={n:108 for n in (2,4,8,16,32,64)} or len(set(q[2:4] for q in exam))!=648
            or len(set(q[1] for q in exam))!=1):
        raise ValueError('incomplete or duplicated transfer test')
    lengths = Counter()
    groups = Counter()
    right = blank = 0
    for a,(group,_,x,y,target) in zip(answers,exam,strict=True):
        n = str(max(len(x),len(y)))
        hit = int(a==target)
        lengths[n] += hit
        groups[group] += hit
        right += hit
        blank += int(a is None)
    return dict(right=right,wrong=len(exam)-right-blank,blank=blank,lengths=dict(lengths),
                groups=dict(groups),passed=min(lengths.values())>=103)


def host_truth(op,x):
    if len(x)==2:
        return exams.third(op,*x)
    a,b,c = x
    return str(int(exams.third(op,a,b))+int(c))


def audit(op,block,ticket):
    if ticket['questions']!=[list(x) for x,_,_ in block]:
        raise ValueError('wrong delayed review')
    return [[a==exams.third(op,*x) for a,x in zip(row,ticket['questions'],strict=True)]
            for row in ticket['answers']]


def switches(op,panels,models):
    histories = {}
    for order in itertools.permutations(panels):
        state = r.start()
        phases = []
        for i,name in enumerate(order):
            block = panels[name]['whole'][72+i*8:80+i*8]
            pair = [models[name][k] for k in ('early','local')]
            ticket = r.ask(state,pair,[x for x,_,_ in block])
            receipt = r.fingerprint(ticket)
            # Round trip before using the feedback. Same exam cost for all proposals.
            state,ticket = json.loads(r.encode([state,ticket]))
            state = r.settle(state,ticket,receipt,audit(op,block,ticket))
            phases.append(state['cell'])
        histories['>'.join(order)] = (state,phases)
    return histories


def mlp(samples,op,exam,controls):
    clean = [(tuple(map(int,x)),int(y),h) for x,y,h in samples if y is not None]
    if not clean:
        return []
    xs,ys,f = zip(*clean)
    seen = {tuple(map(int,x)) for x,_,_ in samples+controls}|{(2,3,0),(8,4,1),(6,2,1)}
    extra = [x for x in itertools.product(range(10),range(10),range(2 if op=='A' else 4))
             if x not in seen]
    results = []
    for seed in range(3):
        for name,targets in [('output',None),('latent',f),('shift',f[-1:]+f[:-1])]:
            model = json.loads(r.encode(auxiliary12.train(xs,ys,targets,seed=seed)))
            cache = {}
            def apply(x):
                if x not in cache:
                    cache[x] = auxiliary12.predict(model,x)
                return cache[x]
            def run(a,b):
                w = max(len(a),len(b))
                state = 0
                digits = []
                for i,j in zip(a.zfill(w)[::-1],b.zfill(w)[::-1]):
                    if not 0<=state<=9:
                        return None
                    y = apply((int(i),int(j),state))
                    if y<0:
                        return None
                    state,digit = divmod(y,10)
                    digits.append(str(digit))
                return (str(state)+''.join(reversed(digits))).lstrip('0') or '0'
            hit = sum(str(apply(x))==host_truth(op,tuple(map(str,x))) for x in extra)
            total = measure([run(a,b) for _,_,a,b,_ in exam],exam)
            results.append(dict(seed=seed,kind=name,unseen=len(extra),correct=hit,exam=total))
    return results


def evaluate(hosts,include_mlp=True):
    out = {}
    for op in OPS:
        panels = {name:h[op] for name,h in hosts.items()}
        models = {}
        for name,p in panels.items():
            w = p['whole']
            models[name] = {m:whole(w,m) for m in ('full','off','shift')}
            models[name].update(early=whole(w[:72]),local=local(p['step']))
        changes = switches(op,panels,models)
        # Seal selection before scoring the separate held-out set.
        exam = [item for item in exams.cases() if item[1]==op]
        questions = [(a,b) for _,_,a,b,_ in exam]
        unused = set(questions)
        model_bank = {}
        for name,p in panels.items():
            if any(x in unused for group in ('whole','compare') for x,_,_ in p[group]):
                raise ValueError('exam overlap')
            for cell in models[name].values():
                model_bank[r.fingerprint(cell)] = cell
        model_bank[r.fingerprint(None)] = None
        cells = list(model_bank.values())
        tested = cold(cells,questions)
        bank = {}
        for cell,answers in zip(cells,tested,strict=True):
            if answers!=[r.predict(cell,*q) for q in questions]:
                raise ValueError('cold mismatch')
            bank[r.fingerprint(cell)] = measure(answers,exam)
        def score(cell):
            return bank[r.fingerprint(cell)]
        arms = {}
        for name,p in panels.items():
            def summary(rows):
                return dict(n=len(rows),readable=sum(y is not None for _,y,_ in rows),
                            right=sum(host_truth(op,x)==y for x,y,_ in rows))
            meta = {k:summary(v) for k,v in p.items()}
            scores = {m:score(c) for m,c in models[name].items()}
            compare = {m:sum(r.predict(c,*x)==exams.third(op,*x) for x,_,_ in p['compare'])
                       for m,c in models[name].items()}
            # Strong direct baseline with a whole-number linear prior, never exported.
            valid = [(int(a),int(b),int(y)) for (a,b),y,_ in p['whole'] if y is not None]
            if valid:
                coeff = induce12.fit([(a,b,0) for a,b,y in valid],[y for a,b,y in valid])
                direct = [str(induce12.predict(coeff,(int(a),int(b),0))) for a,b in questions]
                scores['direct'] = measure(direct,exam)
            arms[name] = dict(teachers=meta,models=models[name],exams=scores,compare=compare)
            if include_mlp:
                arms[name]['neural'] = mlp(p['step'],op,exam,p['audit'])
        routes = {}
        for order,(state,phases) in changes.items():
            names = order.split('>')
            paths = [score(c)['right'] for c in phases]
            overwrite = [score(models[n]['early'])['right'] for n in names]
            frozen = [overwrite[0]]*len(names)
            replace_local = [score(models[n]['local'])['right'] for n in names]
            # Simpler policy ranks each local expert by its teacher's 24 binary audit results.
            best = -1
            by_rate = []
            for n in names:
                votes = arms[n]['teachers']['audit']['right']
                if votes>best:
                    best = votes
                    current = score(models[n]['local'])['right']
                by_rate.append(current)
            routes[order] = dict(state=state,history=paths,overwrite=overwrite,frozen=frozen,rate=by_rate,
                                 local=replace_local,freeze_local=[replace_local[0]]*len(names))
        out[op] = dict(arms=arms,routes=routes)
    return out


if __name__=='__main__':
    data = {n:read(n) for n in (sys.argv[1:] or HOSTS)}
    print(json.dumps(evaluate(data),sort_keys=True,indent=1))
