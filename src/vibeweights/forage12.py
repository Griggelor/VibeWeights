"""Private inflection weights and student-relative, delayed lesson decisions.

Hosts are callbacks identified by an opaque revision. No list of model names,
English answers, test words, task IDs or host rankings is built into the learner.
"""
from collections import Counter
from copy import deepcopy
from hashlib import sha256
import json
from math import isqrt


def encode(obj):
    return json.dumps(obj,sort_keys=True,allow_nan=False,separators=(',',':')).encode()


def word(x):
    return type(x) is str and x.isascii() and x.isalpha() and x.islower()


def transform(x,y):
    if not word(x) or type(y) is not str or y and not word(y):
        raise ValueError('bad pair')
    common = 0
    for a,b in zip(x,y):
        if a!=b:
            break
        common += 1
    if common<2 or 2*common<len(x):
        return None
    tail = y[common:]
    copy = common==len(x) and tail.startswith(x[-1])
    return f'{len(x)-common}:{int(copy)}:{tail[int(copy):]}'


def features(x):
    if not word(x):
        raise ValueError('invalid input')
    shape = ''.join('v' if c in 'aeiou' else 'c' for c in x)
    return {'*':1,'last/'+x[-1]:7,'pair/'+x[-2:]:8,
            'shape/'+shape[-3:]:5,'tail/'+shape[-2:]:2}


def add(model,examples):
    """Sparse multiclass prototype counts. Never edit the original model."""
    result = deepcopy(model)
    seen = set()
    for x,y in examples:
        rule = transform(x,y)
        if x in seen:
            raise ValueError('repeated input')
        seen.add(x)
        if rule is not None:
            weights = result.setdefault(rule,{})
            for f in features(x):
                weights[f] = weights.get(f,0)+1
    return result


def confidence(model,x):
    """Winner and relative score gap. The latter is not a probability."""
    attrs = features(x)
    best = None
    second = 0
    answer = ''
    for rule,row in model.items():
        drop,repeat,tail = rule.split(':')
        cut = len(x)-int(drop)
        if cut<=0:
            continue
        score = sum(scale*row.get(f,0) for f,scale in attrs.items())
        key = (score*10000//isqrt(row['*']*10000),rule)
        if best is None or key>best:
            second = 0 if best is None else best[0]
            best = key
            answer = x[:cut]+x[-1]*int(repeat)+tail
        else:
            second = max(second,key[0])
    strength = 1 if best is None else 1+(best[0]-second)*1023//best[0]
    return answer,strength


def predict(model,x):
    return confidence(model,x)[0]


def gaps(model,checks):
    return [x for x,y in checks if predict(model,x)!=y]


def compare(old,new,checks):
    a,b = (set(gaps(m,checks)) for m in (old,new))
    return len(a-b),len(b-a)


def pick(words,errors,n):
    """Use failed features, but avoid spending the pilot on near copies."""
    seen = Counter()
    freq = Counter(f for x in errors for f in features(x) if f!='*')
    chosen = []
    remaining = {x:features(x) for x in words}
    while remaining and len(chosen)<n:
        def score(x):
            return sum(w*(1+freq[f])*1000//(1+seen[f]) for f,w in remaining[x].items())
        x = min(remaining,key=lambda x:(-score(x),x))
        chosen.append(x)
        seen.update(remaining.pop(x).keys())
    return chosen


def check_rows(rows,used):
    seen = set(used)
    for x,y in rows:
        if not word(x) or not word(y) or x in seen:
            raise ValueError('bad or overlapping judgements')
        seen.add(x)


class Pupil:
    """One transaction per contact. Proposals cannot change committed weights."""
    def __init__(self,prior,checks,pools):
        prior = {t:list(map(tuple,rows)) for t,rows in prior.items()}
        self.tasks = tuple(prior)
        self.seed_words = {t:tuple(x for x,_ in rows) for t,rows in prior.items()}
        if (not self.tasks or any(type(t) is not str or not t for t in self.tasks)
                or set(checks)!=set(prior) or set(pools)!=set(prior)):
            raise ValueError('incompatible tasks')
        self.pools = {t:tuple(pools[t]) for t in prior}
        self.checks = {t:list(map(tuple,checks[t])) for t in prior}
        for t in prior:
            pool = self.pools[t]
            if (not self.checks[t] or not pool or len(set(pool))!=len(pool)
                    or not all(map(word,pool))):
                raise ValueError('bad classroom')
            check_rows(list(prior[t])+self.checks[t],pool)
        self.heads = {t:add({},prior[t]) for t in prior}
        self.used = set()
        self.pending = None
        self.step = 0

    def begin(self,revision,ask,*,policy='paired',subjects=2,batch=8):
        if (self.pending is not None or type(revision) is not str or not revision
                or policy not in ('paired','rate','blind','rotate','keep')
                or type(subjects) is not int or subjects<1 or type(batch) is not int or batch<1):
            raise ValueError('invalid or pending contact')
        failed = {t:gaps(self.heads[t],self.checks[t]) for t in self.tasks}
        order = sorted(self.tasks,key=lambda t:-len(failed[t])/len(self.checks[t]))
        if policy=='rotate':
            start = (self.step*subjects)%len(self.tasks)
            order = self.tasks[start:]+self.tasks[:start]
        offers = {}
        for t in order:
            if len(offers)>=subjects or policy=='keep':
                break
            if not failed[t] and policy!='rotate':
                continue
            pool = [x for x in self.pools[t] if (revision,t,x) not in self.used]
            selected = pick(pool,failed[t],batch)
            if not selected:
                continue
            pairs = [(x,ask(t,x)) for x in selected]
            trial = add(self.heads[t],pairs)
            empty = sum(not y for _,y in pairs)
            unsupported = sum(bool(y) and transform(x,y) is None for x,y in pairs)
            fixes,harms = compare(self.heads[t],trial,self.checks[t])
            provisional = (policy=='blind' or (fixes>harms if policy=='rate'
                                               else fixes>0 and harms==0))
            offers[t] = dict(trial=trial,asked=selected,fixes=fixes,harms=harms,
                             provisional=provisional,empty=empty,unsupported=unsupported)
        data = dict(step=self.step,revision=revision,policy=policy,offers=offers,
                    before=sha256(encode([self.heads,self.checks])).hexdigest())
        ticket = sha256(encode(data)).hexdigest()
        self.pending = data
        return ticket

    def settle(self,ticket,feedback):
        data = self.pending
        if (data is None or sha256(encode(data)).hexdigest()!=ticket
                or data['before']!=sha256(encode([self.heads,self.checks])).hexdigest()
                or set(feedback)!=set(self.tasks)):
            raise ValueError('missing or stale result')
        fresh = {t:list(map(tuple,feedback[t])) for t in self.tasks}
        for t,rows in fresh.items():
            if not rows:
                raise ValueError('missing audit')
            check_rows(rows,self.pools[t]+tuple(x for x,_ in self.checks[t])+self.seed_words[t])
        next_heads = self.heads.copy()
        log = {}
        for t,o in data['offers'].items():
            plus,minus = compare(self.heads[t],o['trial'],fresh[t])
            retain = o['provisional'] and (not minus or data['policy'] in ('blind','rate'))
            if retain:
                next_heads[t] = o['trial']
            log[t] = {k:v for k,v in o.items() if k!='trial'}
            log[t].update(gain=plus,loss=minus,retain=retain)
        self.heads = next_heads
        for t in self.tasks:
            self.checks[t].extend(fresh[t])
        for t,o in data['offers'].items():
            self.used.update((data['revision'],t,x) for x in o['asked'])
        self.pending = None
        self.step += 1
        return log


def bucket(a,b):
    if not all(type(v) is int and 1<=v<=1024 for v in (a,b)):
        raise ValueError('bad relative margins')
    return 0 if a>2*b else 1 if a>b else 4 if b>2*a else 3 if b>a else 2


def adapt(own,trial,checks):
    """Compile the PT11LM preference into five bits per strategy.

    Class zero is the local word, class one the proposed word, class two
    neither. Equal answers cannot repair or break an item and are skipped.
    """
    import numpy as np
    from .retention11lm import Guard

    checks = list(checks)
    check_rows(checks,())
    a = np.array([[1,0],[0,0],[0,0]])
    b = np.array([[0,0],[0,1],[0,0]])
    guard = Guard(a)
    questions,targets = [],[]
    for x,y in checks:
        p,u = confidence(own,x)
        q,v = confidence(trial,x)
        if p!=q:
            questions.append([u,v])
            targets.append(0 if p==y else 1 if q==y else 2)
    if questions:
        guard.teach(0,np.array(questions),a,b,np.array(targets))
    sample = np.array([[3,1],[2,1],[1,1],[1,2],[1,3]])
    choice = guard.predict(sample,a,b)
    rules = {k:choice[k].tolist() for k in ('takeMargin','takeGlobal','takeLearn','takeSafe')}
    fixes,harms = compare(own,trial,checks)
    rules['strict'] = [int(fixes>0 and not harms)]*5
    return rules


def infer_pair(own,trial,rule,x):
    if (type(rule) is not list or len(rule)!=5
            or not all(type(v) is int and v in (0,1) for v in rule)):
        raise ValueError('bad decision')
    p,u = confidence(own,x)
    q,v = confidence(trial,x)
    return (p,q)[rule[bucket(u,v)]]


def investigate(own,checks,pool,ask,*,pilot=8):
    """Offer one source a small trial. Stop, extend, or keep the smaller lesson.

    The same words are also learned from the student's own guesses. All checks
    are pre-existing verification pairs, not ground truth for teacher examples.
    """
    checks = list(checks)
    pool = tuple(pool)
    if (type(pilot) is not int or pilot<1 or not checks or not pool
            or len(set(pool))!=len(pool) or not all(map(word,pool))):
        raise ValueError('bad lesson')
    check_rows(checks,pool)
    errors = gaps(own,checks)
    if not errors:
        return deepcopy(own),dict(calls=0,accepted=0,reason='no-observed-gap')
    order = pick(pool,errors,len(pool))
    seen = []
    best = own
    accepted = 0
    history = []
    for end in sorted({min(pilot,len(pool)),len(pool)}):
        for x in order[len(seen):end]:
            seen.append((x,ask(x)))
        trial = add(own,seen)
        repeat = add(own,[(x,predict(own,x)) for x,_ in seen])
        contrasts = [compare(ref,trial,checks) for ref in (own,repeat,best)]
        history.append(contrasts)
        if not all(gain>0 and loss==0 for gain,loss in contrasts):
            break
        best = trial
        accepted = end
    return deepcopy(best),dict(calls=len(seen),accepted=accepted,history=history,
                               reason='verified' if accepted else 'no-clear-gain')
