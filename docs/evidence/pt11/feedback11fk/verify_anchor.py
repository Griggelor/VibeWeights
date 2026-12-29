"""Rebuild the seven FO councils and their predictions from paid records alone."""
from collections import Counter, defaultdict
from copy import deepcopy
from hashlib import sha256
from itertools import combinations
import json
import re

ARMS = ('local','all','target','follow')
BUDGETS = ('calls','bits')
PANELS = ('ek','next','probe','fresh','markt','atelier','hafen')


def require(ok, label):
    if not ok:
        raise ValueError('FO '+label)


def raw(obj):
    return json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False).encode()


def same(a,b,label):
    require(raw(a)==raw(b),label)


def digest(x):
    return sha256(raw(x)).hexdigest()


def council(labels, learned):
    terms = ['assistant','coordinator','manager']
    cues = ['bravery','calm','joy']
    history = [[label,'local',cue,1,terms[(i+j)%3]] for j,label in enumerate(labels)
               for i,cue in enumerate(cues)]
    school = dict(schema='vw-ek-1',scope='inquiry',labels=labels,withheld=[],
                  weights=[[w,*learned[w]] for w in sorted(learned)],terms=terms,cues=cues,
                  sources=['local'],history=history)
    return dict(schema='vw-el-1',active=labels,school=school)


def trace(pool, arm, budget, row):
    support = defaultdict(Counter)
    labels = Counter()
    for t,k in pool['seed']:
        labels[k] += 1
        for word in set(t.split()):
            support[word][k] += 1
    anchors = {w:(k,n) for w,c in support.items() if len(c)==1 for k,n in c.items() if n>=2}
    learned = anchors.copy()
    offers = [set(t.split()) for t in pool['offers']]
    vocab = set.union(*offers)
    sent = 2+(len(vocab)-1).bit_length()
    replies = {}
    paid = reviews = 0
    opened = []
    for i,(q,answer,s,r,reason) in enumerate(row['log']):
        kind,w,hyp = q
        require(w in vocab and w not in replies and kind in ('word','counter'),'purchase')
        same([s,r],[sent,3 if kind=='word' else 1],'price')
        if kind=='counter':
            require(type(answer) is bool and i<4 and list(support[w])==[hyp],'hypothesis')
        else:
            require(hyp is None and answer in (*labels,'ambiguous','unknown'),'teacher')
        paid += s+r
        choices = {}
        if arm!='local' and i>=4:
            for a,(label,n) in anchors.items():
                if a in replies or a not in vocab:
                    continue
                context = [bag for bag in offers if a in bag]
                if arm=='all':
                    choices[a] = 'offered'
                elif any(learned[b][0]!=label for bag in context for b in bag & learned.keys()):
                    choices[a] = 'conflict'
                elif labels[label]>n and any(len(x&y)==1 for x,y in combinations(context,2)):
                    choices[a] = 'separate'
        if choices:
            require(w in choices and reason==choices[w] and kind=='word','anchor trigger')
            reviews += 1
            if answer!=anchors[w][0]:
                opened += [bag for bag in offers if bag & learned.keys()=={w}]
        else:
            require(reason is None and w not in anchors,'ordinary question')
            if arm=='follow':
                counts = Counter(x for bag in opened if not bag & learned.keys() for x in bag
                                 if x not in replies and len(support.get(x,{}))!=1)
                if counts and max(counts.values())>=2:
                    require(counts[w]>=2,'follow-up')
        learned.pop(w,None)
        label = hyp if answer is True else answer
        if label in labels and not set(support.get(w,{}))-{label}:
            learned[w] = (label,max(2,support.get(w,{}).get(label,0)))
        replies[w] = answer
    same([paid,len(replies)],[row['bits'],row['calls']],'ledger')
    require(0<=144-paid<sent+3 if budget=='bits' else len(replies)==12,'budget')
    model = council(sorted(labels),learned)
    same([digest(model),len(raw(model))],[row['model'],row['size']],'council')
    return learned, reviews


def score(exam,learned):
    def predict(text):
        bag = set(text.split())
        # These are the only two EK operators occurring in this fixed exam.
        if bag & {'nicht','ohne'}:
            return None
        votes = {learned[w][0] for w in bag if w in learned}
        return next(iter(votes)) if len(votes)==1 else None
    old = [predict(t) for t,_ in exam['old']]
    reserve = []
    counts = dict.fromkeys(('right','wrong','missing','false','abstained'),0)
    groups = defaultdict(Counter)
    solved = set()
    for i,(text,expected,group) in enumerate(exam['reserve']):
        value = predict(text)
        reserve.append(value)
        if expected is None:
            result = 'abstained' if value is None else 'false'
        elif value==expected:
            result = 'right'
            solved.add(i)
        else:
            result = 'missing' if value is None else 'wrong'
        counts[result] += 1
        groups[group][result] += 1
    counts.update(groups=groups,old_missed=sum(y!=old[i] for i,(_,y) in enumerate(exam['old'])),
                  pin=digest(reserve),cost=counts['missing']+5*counts['wrong']+4*counts['false'])
    return dict(predictions=[old,reserve],score=counts),solved


def check(data):
    same([data['schema'],data['published'],data['native_read']],['vw-fo-1',0,False],'scope')
    require(set(data['panels'])==set(PANELS),'panels')
    totals = {b:{arm:Counter() for arm in ARMS} for b in BUDGETS}
    for panel in data['panels'].values():
        pool,exam = panel['pool'],panel['exam']
        same(pool['seed'],exam['old'],'old examples')
        require(len(exam['old'])==9 and len(pool['offers'])==36
                and re.fullmatch('[a-f0-9]{64}',panel['teacher']),'inputs')
        same(Counter(k for _,_,k in exam['reserve']),dict(novel=36,shared=6,unknown=3,mixed=6),'test')
        require(set(panel['budgets'])==set(BUDGETS),'conditions')
        models = {}
        for b,arms in panel['budgets'].items():
            require(set(arms)==set(ARMS),'arms')
            local = arms['local']
            for arm in ARMS:
                row = arms[arm]
                same(row['log'][:4],local['log'][:4],'prefix')
                same([row['calls'],row['bits']],[local['calls'],local['bits']],'paired price')
                learned,reviews = trace(pool,arm,b,row)
                output,solved = score(exam,learned)
                models[row['model']] = output
                if arm=='local':
                    base = solved
                same([row['gained'],row['lost']],[sorted(solved-base),sorted(base-solved)],'transfer')
                t = totals[b][arm]
                for key in ('right','wrong','false','missing','old_missed'):
                    t[key] += output['score'][key]
                t.update(calls=row['calls'],bits=row['bits'],reviews=reviews,
                         gained=len(solved-base),lost=len(base-solved))
        same(panel['outputs'],models,'answers')
    same(totals,data['totals'],'totals')
    passes = {}
    for b,arms in totals.items():
        t,l = arms['target'],arms['local']
        passes[b] = (t['right']>=l['right'] and t['wrong']+t['false']<l['wrong']+l['false']
                     and t['old_missed']==0)
    same(data['passed'],passes,'criterion')


def faults(data):
    check(data)
    p = ('panels','atelier')
    r = p+('budgets','bits','target')
    m = data['panels']['atelier']['budgets']['bits']['target']['model']
    changes = [r+('log',4,1,'fotografie'),r+('log',4,2,0),r+('log',4,4,None),
               r+('log',0,0,1,'das'),r+('model','0'*64),r+('size',0),r+('gained',[]),
               r+('lost',[]),r+('calls',1),p+('outputs',m,'predictions',0,0,None),
               p+('outputs',m,'score','wrong',1),('totals','calls','target','right',0),
               ('passed','bits',not data['passed']['bits']),('native_read',True)]
    for *path,key,value in changes:
        mutated = deepcopy(data)
        node = mutated
        for name in path:
            node = node[name]
        node[key] = value
        try:
            check(mutated)
        except ValueError:
            continue
        raise ValueError('undetected FO mutation '+str(path))
    return len(changes)
