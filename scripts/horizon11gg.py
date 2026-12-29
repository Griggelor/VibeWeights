"""One causal stream per workspace, two collective bills, seven policies."""
from collections import Counter
from random import Random
import sys

from vibeweights.assess11fa import PRICE, encode
from vibeweights.choice11gc import features, validate
from vibeweights.horizon11gg import Job, schedule
if __package__:
    from . import choice11gc as gc
else:
    import choice11gc as gc

fr = gc.fr
STARTS = range(816,848)
REPEAT = range(848,880)
SIZES = (1,1,2,4,8)
ARMS = ('joint','static','blind','myopic','fk_fy','fk_risk','list')


def fee(actions):
    return sum(map(PRICE.get,actions))


class Work:
    def __init__(self,models,learner,args,traffic):
        seed,j,g,p,parent,s,kind,_ = args
        self.seed,self.index,self.profile,self.parent,self.kind = seed,j,p,parent,kind
        rng = Random(f'GG-time-{seed}-{j}')
        self.date = rng.choice((2,6,12,17))
        self.risk = (rng.randrange(3),rng.randrange(3))
        self.stream = iter(traffic)
        (self.offers,self.topics,self.window,self.first,self.left,
         self.list,self.n) = gc.setup(models,seed,p,parent,s)
        self.pool = tuple(o.case for o in self.offers)
        xs = features(self.offers,self.n)
        self.base = tuple(0. if o.free=='hold' else models[0].estimate(o.case)['keep']
                          if i<self.n else learner.value(xs[i],o.free)
                          for i,o in enumerate(self.offers))
        self.phase = 0
        self.seen = {}
        def request(c,a):
            stamp = (self.phase,c.key,a)
            if stamp not in self.seen:
                outage = Random(f'GG-outage-{seed}-{j}-{stamp}').randrange(4)<self.risk[self.phase]
                self.seen[stamp] = None if outage else fr.fa.request(seed,g,p,parent,c,a)
            return self.seen[stamp]
        self.contact = request

    def job(self,blind):
        shares = self.forecast if self.phase else self.window.before
        return Job(self.offers,self.topics,shares,self.base,640/fr.ep.TURNS,
                   (20-self.date)*32/fr.ep.TURNS,(0.,0.) if blind else tuple(q/4 for q in self.risk))

    def start(self,orders,limit):
        if self.phase or hasattr(self,'early'):
            raise ValueError('repeated first order')
        self.early = {}
        for order in dict.fromkeys(orders):
            branch = fr.Branch(self.parent,self.pool,limit,self.contact)
            branch.buy(order)
            self.early[order] = branch
        self._initial = tuple(self.early.items()),self.parent,self.date,self.risk

    def audit(self):
        if (tuple(self.early.items()),self.parent,self.date,self.risk)!=self._initial:
            raise ValueError('changed initial orders')
        for action,b in self.early.items():
            b.verify()
            if b.actions!=action:
                raise ValueError('changed binding')
        if (type(self.prefix) is not Counter or any(type(n) is not int or n<1 for n in self.prefix.values())
                or sum(self.prefix.values())!=32*self.date or self._counts!=frozenset(self.prefix.items())):
            raise ValueError('changed early applications')
        if hasattr(self,'_final'):
            if (self.orders,tuple(self.late.items()))!=self._final:
                raise ValueError('changed final orders')
            for (first,last),b in self.late.items():
                b.verify()
                if b.actions!=last or first not in self.early:
                    raise ValueError('changed final binding')

    def observe(self,predictor):
        if self.phase or not hasattr(self,'early'):
            raise ValueError('missing or stale order')
        prefix = Counter()
        for _ in range(self.date):
            block = gc.read(self.stream)
            gc.demand(self.window,block)
            prefix.update(block)
        self.prefix,self._counts = prefix,frozenset(prefix.items())
        self.audit()
        self.forecast = predictor.estimate(self.window)
        self.phase = 1

    def commit(self,orders):
        if self.phase!=1 or hasattr(self,'late'):
            raise ValueError('repeated or premature order')
        self.audit()
        self.late = {}
        for first,end in dict.fromkeys(orders):
            early = self.early[first]
            early.verify()
            # Fork immutable states from paid receipts. Only new queries can
            # reach the teacher in phase two, including when a reply was lost.
            b = fr.Branch(self.parent,self.pool,fee(end),lambda c,a:early.replies[c.key])
            b.buy(first)
            if b.model.pack()!=early.model.pack():
                raise ArithmeticError('different early state')
            b.contact = self.contact
            b.buy(end)
            self.late[first,end] = b
        self.orders = orders
        self._final = orders,tuple(self.late.items())

    def score(self):
        if self.phase!=1 or not hasattr(self,'late'):
            raise ValueError('not committed')
        self.phase = 2
        suffix = Counter(k for _ in range(self.date,20) for k in gc.read(self.stream))
        end = object()
        if next(self.stream,end) is not end:
            raise ValueError('extra traffic')
        self.audit()
        total = self.prefix+suffix
        parent = {k:fr.answer(self.parent,k) for k in total}
        targets = {k:fr.fa.current(self.seed,self.profile,fr.fa.turn_of(k[1]),k) for k in total}
        rows = {}
        for (first,last),b in self.late.items():
            out = Counter()
            for model,counts in ((self.early[first].model,self.prefix),(b.model,suffix)):
                for k,m in counts.items():
                    reply = fr.answer(model,k)
                    out[k,2 if reply is None else int(reply!=targets[k])] += m
            change = (fee(last)-fee(first),int(first!=self.first or last!=self.list))
            rows[first,last] = fr.summarize({'x':b},{'x':out},total,targets,parent,self.pool[:self.n],
                                             fee(last),{'x':change})['x']
        return [self.index,self.kind,self.date,*self.risk,fee(self.first),self.left,
                [rows[k] for k in self.orders]]


def group(work,predictor):
    fk = tuple(w.first for w in work)
    early = sum(map(fee,fk))
    late = sum(w.left for w in work)
    jobs = tuple(w.job(False) for w in work)
    first,static = schedule(jobs,early,late)
    blind,_ = schedule(tuple(w.job(True) for w in work),early,late)
    myopic,_ = schedule(jobs,early,late,myopic=True)
    orders = (first,first,blind,myopic,fk,fk,fk)
    for batch in orders:
        if sum(map(fee,batch))!=early:
            raise ArithmeticError('different first payment')
    for w,actions in zip(work,zip(*orders,strict=True),strict=True):
        w.start(actions,early)
    for w in work:
        w.observe(predictor)
    risk = tuple(w.job(False) for w in work)
    clean = tuple(w.job(True) for w in work)
    final = []
    for arm,locked in zip(ARMS,orders,strict=True):
        if arm=='list':
            plan = tuple(w.list for w in work)
        elif arm=='static':
            plan = static
        else:
            jobs = clean if arm in ('blind','fk_fy') else risk
            _,plan = schedule(jobs,0,late,fixed=locked)
        if sum(validate(w.offers,a,b,late) for w,a,b in zip(work,locked,plan,strict=True))!=late:
            raise ArithmeticError('different second payment')
        final.append(tuple(zip(locked,plan,strict=True)))
    for w,pairs in zip(work,zip(*final,strict=True),strict=True):
        w.commit(pairs)
    results = [w.score() for w in work]
    for w in work:
        w.audit()
    return results


def experiment(seed,models,learner,predictor):
    cases = list(gc.cases([seed]))
    Random('GG-groups-'+str(seed)).shuffle(cases)
    groups = []
    for n in SIZES:
        batch,cases = cases[:n],cases[n:]
        work = tuple(Work(models,learner,item,gc.traffic(seed,item[1],item[-2])) for item in batch)
        groups.append(group(work,predictor))
    return groups


def run(seeds=STARTS,*,repeat=False):
    if type(repeat) is not bool:
        raise ValueError('invalid split')
    seeds = gc.starts(seeds,REPEAT if repeat else STARTS)
    models,learner,predictor = fr.fit.load(),gc.load()[0],gc.fy.load()[0]
    starts = [[seed,experiment(seed,models,learner,predictor)] for seed in seeds]
    records = [[dict(zip(ARMS,r[-1],strict=True)) for batch in groups for r in batch]
               for _,groups in starts]
    return dict(schema='vw-horizon-1',published=0,model=gc.DIGEST,forecast=gc.fy.DIGEST,
                source=fr.fit.DIGEST,arms=ARMS,fields=fr.FIELDS,starts=starts,
                comparison=gc.compare(records,ARMS[0],ARMS))


if __name__=='__main__':
    if sys.argv[1:] not in ([],['--repeat']):
        raise SystemExit('optional --repeat')
    print(encode(run(REPEAT,repeat=True) if sys.argv[1:] else run()).decode())
