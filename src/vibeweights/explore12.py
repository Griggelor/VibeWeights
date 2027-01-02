"""Portable, private procedure discovery. No model catalogue or answer key."""
from collections import Counter
from copy import deepcopy
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
import json

from . import splice12


def encode(obj):
    return json.dumps(obj,sort_keys=True,allow_nan=False,separators=(',',':')).encode()


def digest(obj):
    return sha256(encode(obj)).hexdigest()


def kind(x):
    if (type(x) not in (tuple,list) or len(x)!=2 or
            not all(type(v) is str and v and v.isascii() for v in x)):
        raise ValueError('bad pair')
    if all(v.isdigit() and len(v)<=12 for v in x):
        return 'number'
    if all(v.isalpha() and len(v)<=100 for v in x):
        return 'word'
    raise ValueError('incompatible arguments')


def features(x):
    a,b = map(int,x)
    return 1,a,b,a*a,a*b,b*b


def infer(cell,x):
    tag = kind(x)
    if type(cell) is not list or len(cell)!=3 or cell[0]!=tag:
        raise ValueError('wrong model type')
    _,op,m = cell
    if op=='sum' and tag=='number':
        if (type(m) is not list or len(m)!=6 or
                not all(type(w) is int and abs(w)<=10**12 for w in m)):
            raise ValueError('invalid weights')
        return str(sum(v*w for v,w in zip(features(x),m,strict=True)))
    if op=='splice' and tag=='word':
        return splice12.infer(m,*x)
    if op in (('value',) if tag=='number' else ('length','lexical')):
        if type(m) is not int or m not in (0,1):
            raise ValueError('invalid branch')
        key = {'value':int,'length':len,'lexical':str}[op]
        return x[m if key(x[0])>=key(x[1]) else 1-m]
    raise ValueError('invalid operation')


def seed():
    return [['number','sum',[0,1,1,0,0,0]],['number','sum',[0,0,0,0,1,0]],
            ['word','splice',[['a','all',False],['b','all',False]]],
            ['word','splice',[['b','all',False],['a','all',False]]]]


def select(bank,cues):
    """Select, never fit, from examples accompanying the user's request."""
    if len(cues)<2 or len({tuple(x) for x,_ in cues})!=len(cues):
        raise ValueError('need distinct examples')
    tag = kind(cues[0][0])
    if any(kind(x)!=tag or type(y) is not str for x,y in cues):
        raise ValueError('bad context')
    eligible = [cell for cell in bank if cell[0]==tag and
                all(y and infer(cell,x)==y for x,y in cues)]
    return eligible[0] if len(eligible)==1 else None


def polynomials(rows):
    """Recover up to two coefficients by exact linear solves, robust to outliers."""
    pairs = [(features(x),int(y)) for x,y in rows if y and y.isascii() and y.isdigit() and len(y)<=12]
    found = set()
    for a,y in pairs:
        for i,v in enumerate(a):
            if v and not y%v:
                w = [0]*6
                w[i] = y//v
                found.add(tuple(w))
    for (a,y),(b,z) in combinations(pairs,2):
        for i,j in combinations(range(6),2):
            det = a[i]*b[j]-b[i]*a[j]
            u,v = y*b[j]-z*a[j],z*a[i]-y*b[i]
            if det and not (u%det or v%det):
                w = [0]*6
                w[i],w[j] = u//det,v//det
                if max(map(abs,w))<=10**12:
                    found.add(tuple(w))
    return [['number','sum',list(w)] for w in sorted(found,
            key=lambda row:(sum(v!=0 for v in row),sum(map(abs,row)),row))]


@lru_cache(maxsize=1)
def _text():
    return [['word','splice',m] for m in splice12.basis()]


@lru_cache(maxsize=512)
def _outputs(x):
    return tuple(infer(m,x) for m in _text())


def rank(rows,split=True):
    tag = kind(rows[0][0])
    if (len({tuple(x) for x,_ in rows})!=len(rows) or
            any(kind(x)!=tag or type(y) is not str for x,y in rows)):
        raise ValueError('bad observations')
    if tag=='word':
        preds = [_outputs(tuple(x)) for x,_ in rows]
        choices = [(sum(bool(y) and p[i]==y for p,(_,y) in zip(preds,rows,strict=True)),m)
                   for i,m in enumerate(_text())]
        models = []
        branches = ('length','lexical')
    else:
        choices = []
        models = polynomials(rows)
        branches = ('value',)
    if split:
        models.extend([tag,k,m] for k in branches for m in (0,1))
    choices.extend((sum(infer(m,x)==y for x,y in rows),m) for m in models)
    return sorted(((hits,deepcopy(m)) for hits,m in choices if hits>=2),
                  key=lambda p:-p[0])


def distinguish(options,pool,previous):
    """Maximise disagreement, then cover the underrepresented input direction."""
    def direction(x):
        a,b = map(int,x) if kind(x)=='number' else map(len,x)
        return a>=b
    seen = Counter(map(direction,previous))
    def score(x):
        counts = Counter(infer(m,x) for m in options)
        return (-sum(v*v for v in counts.values()),-seen[direction(x)])
    return max(pool,key=score)


def explore(bank,words,ask,*,additional,split=True,policy='active',rng=None):
    """Only ask for observations through the callback. Return a proposed head."""
    if (policy not in ('active','first','fixed','random') or
            type(additional) is not int or additional<0 or len(words)<2 or
            len(set(words))!=len(words) or any(kind(x)!=kind(words[0]) for x in words)):
        raise ValueError('bad lesson')
    rows = [(x,ask(x)) for x in words[:2]]
    if select(bank,rows) is not None:
        return None,rows,'known'
    pool = list(words[2:])
    for turn in range(min(additional,len(pool))+1):
        choices = rank(rows,split)
        if (turn==additional or not pool or policy=='first' or
                (choices and choices[0][0]>=3 and
                 (len(choices)==1 or choices[0][0]>choices[1][0]))):
            break
        if policy=='random':
            x = rng.choice(pool)
        elif policy=='fixed':
            x = pool[0]
        else:
            top = [m for n,m in choices if n==choices[0][0]]
            x = distinguish(top,pool,[k for k,_ in rows])
        pool.remove(x)
        rows.append((x,ask(x)))
    if not choices:
        return None,rows,'unexplained'
    trial = choices[0][1]
    if trial in bank:
        return None,rows,'duplicate'
    return trial,rows,'proposed'


class Archive:
    """A proposal binds the host revision, examples, current parent and predictions."""
    def __init__(self):
        self.parents = seed()
        self.records = []
        self.pending = None

    def bank(self,without=()):
        without = set(without)
        if not without<={r['source'] for r in self.records}:
            raise ValueError('unknown source')
        bank = deepcopy(self.parents)
        for r in self.records:
            if r['accepted'] and r['source'] not in without and r['cell'] not in bank:
                bank.append(deepcopy(r['cell']))
        return bank

    def begin(self,source,cell,rows,tests):
        if (self.pending is not None or type(source) is not str or not source or
                len(tests)!=2 or tuple(tests[0])==tuple(tests[1]) or cell in self.bank() or
                len(rows)!=len({tuple(x) for x,_ in rows}) or
                set(map(tuple,tests)) & {tuple(x) for x,_ in rows}):
            raise ValueError('invalid or overlapping offer')
        if sum(infer(cell,x)==y and bool(y) for x,y in rows)<2:
            raise ValueError('unsupported offer')
        output = [infer(cell,x) for x in tests]
        data = dict(source=source,cell=cell,training=digest(rows),tests=tests,
                    predictions=output,step=len(self.records),parent=digest(self.bank()))
        self.pending = json.loads(encode(data))
        return digest(data),output

    def _validate(self,data):
        if (type(data) is not dict or type(data.get('source')) is not str or not data['source']
                or data['cell'] in self.bank() or type(data['step']) is not int
                or data['step']!=len(self.records) or data['parent']!=digest(self.bank())
                or len(data['tests'])!=2 or len(set(map(tuple,data['tests'])))!=2
                or [infer(data['cell'],x) for x in data['tests']]!=data['predictions']
                or type(data['training']) is not str or len(data['training'])!=64):
            raise ValueError('inconsistent transition')

    def settle(self,ticket,bits):
        data = self.pending
        if (not data or ticket!=digest(data) or data['parent']!=digest(self.bank()) or
                data['step']!=len(self.records) or len(bits)!=2 or
                any(v is not None and type(v) is not bool for v in bits)):
            raise ValueError('stale or invalid judgement')
        self._validate(data)
        accepted = all(v is True for v in bits)
        self.records.append(dict(data,feedback=list(bits),accepted=accepted))
        self.pending = None
        return accepted

    def dump(self):
        return encode(dict(records=self.records,pending=self.pending))

    @classmethod
    def load(cls,raw,checksum):
        if sha256(raw).hexdigest()!=checksum:
            raise ValueError('changed state')
        data = json.loads(raw)
        out = cls()
        for r in data['records']:
            out._validate(r)
            if (len(r['feedback'])!=2
                    or any(v is not None and type(v) is not bool for v in r['feedback'])
                    or type(r['accepted']) is not bool or r['accepted']!=all(r['feedback'])):
                raise ValueError('invalid history')
            out.records.append(r)
        out.pending = data['pending']
        if out.pending is not None:
            out._validate(out.pending)
        if out.dump()!=raw:
            raise ValueError('noncanonical state')
        return out
