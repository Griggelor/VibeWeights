"""Whole-example studies. Answer functions are only used by the examiner."""
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'reason'))
import experiment as e
import fresh
from vibeweights import compose12 as c, guard12 as g, discover12 as d, induce12 as linear, reason12 as r


def detached(models, pairs):
    # No training data, answer key, Qwen weights, installed packages or task identifiers.
    reader = """import json,sys
sys.path.insert(0,'.')
from compose12 import predict
models,pairs = json.load(sys.stdin)
print(json.dumps([[predict(m,x,y) for x,y in pairs] for m in models]))
"""
    with tempfile.TemporaryDirectory() as work:
        shutil.copy(c.__file__,work)
        result = subprocess.run([sys.executable,'-I','-B','-S','-W','error','-c',reader],
            cwd=work, input=r.encode([models,pairs]), capture_output=True, timeout=60, check=True)
    return json.loads(result.stdout)


def study():
    cases = list(fresh.new_pairs())
    if len(set(cases))!=192:
        raise ValueError('bad panel')
    records = []
    learned = {}
    exam = {}
    def submit(task, source, arm, seed, trial):
        model = trial['cell']
        if model is not None:
            if not c.valid(model):
                raise ValueError('invalid child')
            learned[r.fingerprint(model)] = model
        records.append(dict(task=task,source=source,arm=arm,seed=seed,**trial))

    def test(task,source,rows,fn):
        if any((a,b) in cases or (b,a) in cases for a,b,y in rows):
            raise ValueError('teaching leakage')
        def check(a,b,y):
            if (a,b) in cases or (b,a) in cases:
                raise ValueError('control leakage')
            return str(fn(int(a),int(b))) == y
        gold = [str(fn(int(a),int(b))) for a,b in cases]
        if exam.setdefault(task,gold)!=gold:
            raise ValueError('inconsistent reference')
        coeff = linear.fit([(int(a),int(b),0) for a,b,y in rows],[int(y) for a,b,y in rows])
        affine = [str(linear.predict(coeff,(int(a),int(b),0))) for a,b in cases]
        cell = d.learn(rows)
        old = [d.solve(cell,a,b) for a,b in cases]
        proposed = c.learn(rows)
        # Compare simple most-matches in exactly the same expression family, with no feedback.
        labels = [int(y) for a,b,y in rows]
        choices = list(c._proposals([(a,b) for a,b,_ in rows]))
        tree, values = max(choices,key=lambda p: sum(a==b for a,b in zip(p[1],labels,strict=True)))
        submit(task,source,'exact',0,dict(cell=proposed))
        submit(task,source,'votes',0,dict(cell=dict(expression=tree,examples=len(rows)),
            matches=sum(a==b for a,b in zip(values,labels,strict=True)),vectors=len(choices)))
        for arm, out in [('linear',affine),('PT12I',old)]:
            submit(task,source,arm,0,dict(cell=None,right=sum(x==y for x,y in zip(gold,out,strict=True)),
                    abstain=out.count(None)))
        for seed in range(5 if source!='synthetic' else 1):
            for arm in ['active','fixed','shift','blind']:
                data = rows if arm!='shift' else [(a,b,rows[i-1][2]) for i,(a,b,_) in enumerate(rows)]
                trial = g.compose(data,check,review=check,seed=seed,active=arm!='fixed',prior=arm!='blind')
                submit(task,source,arm,seed,trial)
    captures = json.loads((e.HERE/'captures.json').read_bytes())
    for name in e.HOSTS:
        if sha256((e.HERE/(name+'.json')).read_bytes()).hexdigest()!=captures[name+'.json']:
            raise ValueError('source changed')
        for op, data in e.read(name).items():
            rows = [(a,b,y) for (a,b),y,_ in data['whole']]
            if len(rows)!=96 or len(set((a,b) for a,b,_ in rows))!=96:
                raise ValueError('missing inputs')
            test(op,name,rows,lambda a,b:a+b if op=='A' else 3*a+b)
    inputs = Random(12044).sample([(i,j) for i in range(11,99) for j in range(11,99)],24)
    for task, fn in [('product',lambda x,y:x*y),('square',lambda x,y:x*x+y),
                     ('distance',lambda x,y:abs(x-y)),('B',lambda x,y:3*x+y),
                     ('outside',lambda x,y:x**3+y**3)]:
        test(task,'synthetic',[(str(x),str(y),str(fn(x,y))) for x,y in inputs],fn)
    answers = dict(zip(learned,detached(list(learned.values()),cases),strict=True))
    summary = defaultdict(lambda: [0]*6)
    for row in records:
        if 'right' not in row:
            out = answers.get(r.fingerprint(row['cell']),[None]*len(cases))
            row.update(right=sum(a==b for a,b in zip(out,exam[row['task']],strict=True)),
                       abstain=out.count(None))
        group = row['source'] if row['source']=='synthetic' else 'host'
        s = summary[group,row['task'],row['arm']]
        s[0]+=1
        s[1]+=row['right']==192
        s[2]+=row['abstain']==192
        s[3]+=len(row.get('trace',[]))
        s[4]+=len(row.get('checks',[]))
        s[5]+=row.get('compared',0)
    for key,v in summary.items():
        print(*key,*v)
    return records


if __name__=='__main__':
    data = r.encode(study())+b'\n'
    path = Path(__file__).with_name('transfer.json')
    if sys.argv[1:]==['--record']:
        path.write_bytes(data)
    elif data!=path.read_bytes():
        raise ValueError('unexpected transfer result')
