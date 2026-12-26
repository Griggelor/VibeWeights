"""Learn question choice by predicting observed closure. No reference answers required."""
from dataclasses import dataclass, field
import math
import random

from .access11bc import strip_style
from .outcomes11bl import OutcomePolicy
from .questions11bc import Conversation, DOMAINS


# Time scales are candidate hypotheses. A student's priors, breakpoints, counts
# and relative evidence can change, but never the mathematical answer engine.
RATES = (1., .94, .72)
VERSION = 1


def number(x):
    return type(x) in (float,int) and math.isfinite(x)


def probability(cell):
    hit, seen = cell
    return (hit+1)/(seen+3)


def distribution(logs):
    high = max(logs)
    weights = [math.exp(v-high) for v in logs]
    total = sum(weights)
    return [w/total for w in weights]


@dataclass
class Expert:
    rank: int
    axis: str = ''
    cut: float = 0.
    evidence: float = 0.
    cells: dict = field(default_factory=dict)

    def side(self, features):
        if not self.axis:
            return 0
        value = features.get(self.axis)
        return int(value>self.cut) if number(value) else 2

    def predict(self, features, key):
        return probability(self.cells.get((self.side(features),key),(0.,0.)))

    def learn(self, features, key, closed, base):
        # Prequential gain relative to a shared global predictor, *before*
        # updating the chosen field. Missing counterfactuals remain missing.
        p = self.predict(features,key)
        ratio = p/base if closed else (1-p)/(1-base)
        self.evidence = .985*self.evidence + math.log(ratio)
        rate = RATES[self.rank]
        side = self.side(features)
        for k,(h,n) in self.cells.items():
            self.cells[k] = (rate*h,rate*n)
        hits, seen = self.cells.get((side,key),(0.,0.))
        self.cells[side,key] = (hits+int(closed),seen+1)

    def export(self):
        return [self.rank,self.axis,self.cut,self.evidence,
                [[s,k,h,n] for (s,k),(h,n) in sorted(self.cells.items())]]


class Bank:
    def __init__(self,prior):
        self.prior = prior
        self.experts = [Expert(i) for i in range(len(RATES))]
        self.last = {}
        self.n = 0

    def weights(self):
        # Share the contextual prior mass across discovered splits. Duplicate
        # regions cannot gain influence merely by multiplying hypotheses.
        splits = max(1,len(self.experts)//len(RATES)-1)
        return distribution([e.evidence+math.log(self.prior[e.rank + len(RATES)*bool(e.axis)])
                             - (math.log(splits) if e.axis else 0.) for e in self.experts])

    def predict(self, features, keys):
        mix = self.weights()
        return {key:math.fsum(w*e.predict(features,key)
                              for w,e in zip(mix,self.experts,strict=True)) for key in keys}

    def learn(self, features, key, closed):
        base = self.experts[0].predict(features,key)
        for e in self.experts:
            e.learn(features,key,closed,base)
        self.n += 1
        # Propose regions strictly AFTER feedback. A new split receives no
        # invented past outcomes. The short-term history holds a scalar per axis.
        for axis,x in sorted(features.items()):
            if not number(x):
                continue
            prev = self.last.get(axis)
            self.last[axis] = x
            if prev is None or x==prev:
                continue
            cut = (prev+x)/2
            if any(e.axis==axis and e.cut==cut for e in self.experts):
                continue
            self.experts.extend(Expert(i,axis,cut) for i in range(len(RATES)))
        # Retain logarithmically many competing regions with more experience.
        m = len(RATES)
        budget = 5+int(math.log2(self.n+1))
        while len(self.experts)>m*(1+budget):
            weakest = min(range(m,len(self.experts),m),
                          key=lambda i:max(e.evidence for e in self.experts[i:i+m]))
            del self.experts[weakest:weakest+m]

    def method(self):
        # Export a preference over representations and forgetting rates only.
        values = [0.]*len(self.prior)
        for e,w in zip(self.experts,self.weights(),strict=True):
            values[e.rank+len(RATES)*bool(e.axis)] += w
        return tuple(.9*w + .1/len(values) for w in values)

    def export(self):
        return dict(n=self.n,last=dict(self.last),experts=[e.export() for e in self.experts])


class Adaptive:
    def __init__(self,prior=None):
        self.prior = tuple(prior) if prior is not None else (1./(2*len(RATES)),)*(2*len(RATES))
        if (len(self.prior)!=2*len(RATES) or not all(number(x) and 0<x<1 for x in self.prior)
                or not math.isclose(sum(self.prior),1.,rel_tol=0,abs_tol=1e-10)):
            raise ValueError('invalid learning prior')
        self.banks = {}

    def choose(self, fields, features, rng):
        group = OutcomePolicy.context(fields)
        if len(group)==1:
            return group[0]
        if rng.random()<.10:
            return rng.choice(group)
        bank = self.banks.get(group)
        if bank is None:
            return rng.choice(group)
        scores = bank.predict(features,group)
        high = max(scores.values())
        return rng.choice([k for k in group if scores[k]==high])

    def observe(self, fields, features, key, closed):
        group = OutcomePolicy.context(fields)
        if len(group)<2 or key not in group or type(closed) is not bool:
            raise ValueError('invalid feedback')
        if group not in self.banks:
            self.banks[group] = Bank(self.prior)
        self.banks[group].learn(features,key,closed)

    def method(self):
        if not self.banks:
            return self.prior
        rows = [b.method() for b in self.banks.values()]
        return tuple(math.fsum(col)/len(rows) for col in zip(*rows,strict=True))

    def export(self):
        return dict(version=VERSION,prior=list(self.prior),
                    banks=[[list(k),b.export()] for k,b in sorted(self.banks.items())])


class AdaptivePractice(Conversation):
    """Separate from the ordinary saved BC note. No examples in the inference state."""
    def __init__(self,anchor,reader,weights,seed=None,*,prior=None):
        super().__init__(None,anchor,reader,weights)
        self.rng = random.Random(seed)
        self.policy = Adaptive(prior)
        self.updates = 0
        self.pending_group = ()

    def choose(self,options):
        self.pending_group = OutcomePolicy.context(options)
        return self.policy.choose(options,self.frame.facts,self.rng)

    def execute(self,text):
        content,_ = strip_style(text)
        command = content.casefold().partition(' ')[0]
        if command in ('merken','öffnen'):
            raise ValueError('Keine Aufgabennotizen in der adaptiven Übung.')
        if command=='widerruf':
            if text.strip().casefold()!='widerruf':
                raise ValueError('Widerruf einzeln eingeben.')
            self.clear()
            self.policy,self.pending_group,self.updates = Adaptive(),(),0
            return dict(kind='info',reply='Adaptive Übung gelöscht.',updates=0)
        previous = self.policy,self.pending_group,self.updates
        group,key = self.pending_group,self.pending
        features = dict(self.frame.facts) if self.frame else {}
        if command=='korrektur':
            self.policy,self.pending_group,self.updates = Adaptive(),(),0
        try:
            result = super().execute(text)
        except ValueError:
            self.policy,self.pending_group,self.updates = previous
            raise
        if command=='angabe' and len(group)>1:
            self.policy.observe(group,features,key,result['kind']=='result')
            self.updates += 1
        if command=='korrektur':
            result['reset'] = True
        result['updates'] = self.updates
        return result
