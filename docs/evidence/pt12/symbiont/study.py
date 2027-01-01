"""Paired host switches, growth, and cold recovery from independently usable weights."""
from dataclasses import replace
from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unicodedata

from vibeweights import host_choice12 as control, symbiont12 as student
from observe import SOURCES

HERE = Path(__file__).resolve().parent
HOSTS = ('base','instruct','short')
DOMAINS = control.DOMAINS


def unit(d,text):
    value = unicodedata.normalize('NFC',text)
    return value if d=='symbol' else value.casefold()


def course():
    labels = {}
    for line in (HERE/'facts.tsv').read_text('utf8').splitlines():
        d,q,*answers = line.split('\t')
        if not answers or (d,q) in labels or d not in DOMAINS:
            raise ValueError('bad course')
        labels[d,q] = {unit(d,s) for a in answers for s in a.split('|')}
    groups = [[] for _ in range(4)]
    for d in DOMAINS:
        keys = sorted([k for k in labels if k[0]==d],
                      key=lambda k:sha256(('/'.join(('PT12',*k))).encode()).digest())
        if len(keys)!=60:
            raise ValueError('wrong course size')
        for bucket,segment in zip(groups,(keys[:12],keys[12:36],keys[36:54],keys[54:]),strict=True):
            bucket.extend(segment)
    return labels,*groups


def read(name,keys,capture=None):
    raw = json.loads((HERE/((capture or name)+'.json')).read_bytes())
    repo,rev,digest = SOURCES['base' if name=='short' else name]
    depth = 14 if name=='short' else 28
    if (raw['name'],raw['repo'],raw['revision'],raw['sha256'],raw['depth'],raw['sites'])!=(
            name,repo,rev,digest,depth,[7,14] if depth==14 else [14,24]):
        raise ValueError('host mismatch')
    offers = {}
    for row in raw['rows']:
        offer = control.Offer(**dict(row,features=tuple(row['features']),gaps=tuple(row['gaps'])))
        if offer.key in offers:
            raise ValueError('repeated offer')
        offers[offer.key] = offer
    if set(offers)!=set(keys):
        raise ValueError('incomplete host')
    return offers


def shifted(host,pools):
    # Rotate observations only within a split and domain, never bring exam inputs into training.
    result = {}
    for pool in pools:
        for d in DOMAINS:
            keys = [k for k in pool if k[0]==d]
            for a,b in zip(keys,keys[-1:]+keys[:-1],strict=True):
                result[a] = replace(host[a],features=host[b].features)
    return result


def ok(labels,k,s):
    return bool(s) and unit(k[0],s) in labels[k]


def evaluate(labels,keys,replies):
    right = sum(ok(labels,k,replies[k]) for k in keys)
    silent = sum(not replies[k] for k in keys)
    wrong = len(keys)-right-silent
    return dict(right=right,wrong=wrong,silent=silent,score=right-wrong,safe=right-4*wrong)


def measure(labels,prior,extra,initial,replies):
    repairs = sum(not ok(labels,k,initial[k]) and ok(labels,k,replies[k]) for k in prior)
    harms = sum(ok(labels,k,initial[k]) and not ok(labels,k,replies[k]) for k in prior)
    old = evaluate(labels,prior,replies)
    if old['right'] != evaluate(labels,prior,initial)['right']+repairs-harms:
        raise ArithmeticError('paired mismatch')
    return dict(all=evaluate(labels,prior+extra,replies),old=old,
                new=evaluate(labels,extra,replies),repairs=repairs,harms=harms)


def learn(host,controls,keys,judge,method,n=12,active=False):
    audits = control.probe([host[k] for k in controls],judge,n,method!='output',active)
    scores = control.assess(method,audits,[host[k] for k in keys])
    return scores,[o.key for o in audits]


def transfer(first,second,old,prior,extra,probes,judge,method,n=12,active=False):
    before,_ = learn(first,probes,prior,judge,method)
    after,used = learn(second,probes,prior+extra,judge,method,n,active)
    answers = {k:control.choose(method,old.get(k),before.get(k,0.),
                                second[k].answer or None,after[k]) for k in prior+extra}
    return answers,used


def train(replies):
    return student.train([(*k,a) for k,a in replies.items() if a])


def cold(packet,keys):
    # New process sees only reader, weights and question keys, no reference answers.
    code = """import json,sys,runpy
from pathlib import Path
model=runpy.run_path('reader.py')
packet=Path('student.vw').read_bytes()
result=[model['predict'](packet,*k) for k in json.load(sys.stdin)]
if any(x in sys.modules for x in ('numpy','torch','transformers','vibeweights')):
    raise RuntimeError('teacher dependency')
print(json.dumps(result))"""
    with tempfile.TemporaryDirectory() as root:
        path = Path(root)
        shutil.copyfile(student.__file__,path/'reader.py')
        (path/'student.vw').write_bytes(packet)
        actual = subprocess.run([sys.executable,'-I','-S','-B','-W','error','-c',code],
            input=json.dumps(keys),cwd=root,capture_output=True,check=True,timeout=60,text=True)
    return dict(zip(keys,json.loads(actual.stdout),strict=True))


def detach(replies,keys):
    packet = train(replies)
    observed = cold(packet,keys)
    if any(observed[k]!=replies.get(k) for k in keys):
        raise ArithmeticError('teaching or abstention mismatch')
    return dict(**student.stats(packet),sha256=sha256(packet).hexdigest(),
                checked=len(keys)),observed,packet


def study(outdir=None,prefix=""):
    labels,probes,prior,extra,unseen = course()
    def judge(o):
        if o.key not in probes:
            raise ValueError('exam feedback')
        return ok(labels,o.key,o.answer)
    # Exam questions are never presented to either selection or training.
    keys = prior+extra+unseen
    hosts = {name:read(name,labels,prefix+name) for name in HOSTS}
    blank = detach({},keys)[0]
    exposures = {}
    initial = {}
    for name,h in hosts.items():
        answers = {k:o.answer or None for k,o in h.items()}
        state,actual,_ = detach({k:answers[k] for k in prior},keys)
        initial[name] = {k:actual[k] for k in prior}
        exposures[name] = dict(start=state,old=evaluate(labels,prior,actual),
                               all=evaluate(labels,prior+extra,answers),
                               probes=evaluate(labels,probes,answers),
                               domains={d:evaluate(labels,[k for k in prior+extra if k[0]==d],answers)
                                        for d in DOMAINS})
    runs = {}
    for a,b in permutations(HOSTS,2):
        paths = {b:hosts[b]}
        if b=='short':
            alternate = hosts['instruct' if a=='base' else 'base']
            for d in DOMAINS:
                paths['short+'+d] = {k:alternate[k] if k[0]==d else o for k,o in hosts[b].items()}
        for name,h in paths.items():
            baseline,old = hosts[a],initial[a]
            row = dict(methods={},growth={},stages={})
            for m in control.METHODS:
                left,right = baseline,h
                if m=='shift':
                    left = shifted(baseline,[probes,prior])
                    right = shifted(h,[probes,prior,extra])
                target,_ = transfer(left,right,old,prior,extra,probes,judge,m)
                if m=='latent':
                    state,result,packet = detach(target,keys)
                    row['growth'] = state
                    row['unseen'] = evaluate(labels,unseen,result)
                    if outdir is not None:
                        (outdir/(a+'-to-'+name+'.vw')).write_bytes(packet)
                    target = result
                row['methods'][m] = measure(labels,prior,extra,old,target)
            for m in ('output','latent'):
                for policy in ('first','active'):
                    for n in (3,6,12):
                        target,asked = transfer(baseline,h,old,prior,extra,probes,judge,m,n,policy=='active')
                        score = measure(labels,prior,extra,old,target)
                        if n==12 and row['methods'][m]!=score:
                            raise ArithmeticError('audit order mismatch')
                        row['stages'][f'{m}-{policy}-{n}'] = dict(**score,asked=asked)
            runs[a+'>'+name] = row
    # Deliberately change the associations. The same reader must now emit the changed outputs.
    active = [(k,a) for k,a in initial['base'].items() if a]
    changed = {k:active[i-1][1] for i,(k,_) in enumerate(active)}
    state,result,_ = detach(changed,keys)
    mutations = sum(result[k]!=a for k,a in active)
    if mutations<1:
        raise ArithmeticError('non-discriminating intervention')
    return dict(blank=blank,intervention=mutations,hosts=exposures,runs=runs)


if __name__=='__main__':
    dest = Path(sys.argv[1]) if len(sys.argv)>1 else None
    if dest is not None:
        dest.mkdir(exist_ok=True,parents=True)
    print(json.dumps(study(dest),ensure_ascii=False,sort_keys=True,separators=(',',':')))
