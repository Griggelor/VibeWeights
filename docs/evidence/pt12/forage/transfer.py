"""Evaluate marginal gain, including the cost of lost correct answers."""
from collections import defaultdict, Counter
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import exam
import study as s
from vibeweights import forage12 as f

ROOT = Path(__file__).resolve().parent


def freeze(hosts):
    trials = {}
    for task in s.TASKS:
        for n in (0,4,8,12):
            prior = f.add({},exam.SEED[task][:n])
            checks = exam.AUDIT[task]
            local = f.add(prior,checks)
            for k,host in hosts.items():
                for limit in (8,24):
                    words = f.pick(s.POOLS[task],f.gaps(prior,checks),limit)
                    trial = f.add(prior,[(x,host[task,x]) for x in words])
                    rehearsal = f.add(prior,[(x,f.predict(prior,x)) for x in words])
                    choice = f.adapt(prior,trial,checks)
                    key = f'{task}/{n}/{k}/{limit}'
                    trials[key] = dict(own=prior,trial=trial,choice=choice,local=local,rehearsal=rehearsal)
    return trials


def cold(trials):
    code = """import json,sys
sys.path.insert(0,'.')
from forage12 import predict,infer_pair
data,words=json.load(sys.stdin)
out={}
for i,(row,questions) in enumerate(zip(data,words,strict=True)):
    result={k:[predict(row[k],x) for x in questions] for k in ('own','local','trial','rehearsal')}
    for k,rule in row['choice'].items():
        result[k]=[infer_pair(row['own'],row['trial'],rule,x) for x in questions]
    out[str(i)]=result
if any(k in sys.modules for k in ('study','exam','numpy','lessons')):
    raise ValueError('not isolated')
print(json.dumps(out))"""
    with tempfile.TemporaryDirectory() as work:
        shutil.copyfile(f.__file__,Path(work)/'forage12.py')
        questions = [[x for x,_ in exam.TEST[key.split('/')[0]]] for key in trials]
        p = subprocess.run([sys.executable,'-I','-S','-B','-W','error','-c',code],cwd=work,
                           input=f.encode([list(trials.values()),questions]),capture_output=True,check=True)
    data = json.loads(p.stdout)
    return {key:data[str(i)] for i,key in enumerate(trials)}


def run():
    hosts = s.source()
    trials = freeze(hosts)
    predictions = cold(trials)
    results = {}
    for limit in (8,24):
        stats = defaultdict(Counter)
        confusion = defaultdict(Counter)
        rows = {}
        for key,out in predictions.items():
            task,n,k,budget = key.split('/')
            if int(budget)!=limit:
                continue
            row = trials[key]
            pairs = exam.TEACH[task]
            old = sum(f.predict(row['own'],x)==y for x,y in pairs)
            teacher = sum(hosts[k][task,x]==y for x,y in pairs)
            fixes,harms = f.compare(row['own'],row['trial'],exam.AUDIT[task])
            def hits(method):
                return {i for i,(p,(_,y)) in enumerate(zip(out[method],exam.TEST[task],strict=True)) if p==y}
            base = hits('own')
            delta = len(hits('trial'))-len(base)
            truth = 'positive' if delta>0 else 'negative' if delta<0 else 'neutral'
            for mode,decision in [('strict',fixes>0 and not harms),('global',fixes>harms),
                                  ('stronger',teacher>old),('always',True)]:
                confusion[mode][('accept_' if decision else 'skip_')+truth]+=1
            repeat_plus,repeat_minus = f.compare(row['rehearsal'],row['trial'],exam.AUDIT[task])
            net = len(hits('trial'))-max(len(base),len(hits('rehearsal')))
            value = 'positive' if net>0 else 'negative' if net<0 else 'neutral'
            accept = fixes>0 and not harms and repeat_plus>0 and not repeat_minus
            confusion['extra'][('accept_' if accept else 'skip_')+value]+=1
            by_method = {}
            for method in out:
                end = hits(method)
                plus,minus = len(end-base),len(base-end)
                stats[method].update(right=len(end),gain=plus,loss=minus)
                by_method[method]=[len(end),plus,minus]
            rows[key] = dict(direct=[old,teacher],audit=[fixes,harms],scores=by_method,extra=net,request=accept)
        print(limit,dict(stats))
        print(dict(confusion))
        results[str(limit)] = dict(rows=rows,stats=stats,confusion=confusion)
    return results


if __name__=='__main__':
    data = f.encode(run())+b'\n'
    path = ROOT/'transfer.json'
    if sys.argv[1:]==['--record']:
        path.write_bytes(data)
    elif data!=path.read_bytes():
        raise ValueError('changed results')
