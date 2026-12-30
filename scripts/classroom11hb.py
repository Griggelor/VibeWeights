"""Private, sequential FT classrooms. Only GY price tables cross the allocation boundary."""
from dataclasses import dataclass, replace
from random import Random
from threading import Lock
import sys

from vibeweights import classroom11hb as hb
from vibeweights.assess11fa import encode, pin

if __package__:
    from . import grants11gy as prior
else:
    import grants11gy as prior

lab = prior.lab
go, gg, ft, gs, gy = lab.go, lab.gg, lab.ft, lab.gs, hb.gy
WORDS = gg.WORDS
ARMS = ('joint','flex','nowait','blind','short','equal','own','matched','local','mean','withdrawn')
KINDS = prior.KINDS
FIRST = 38512
GROUPS = {'train':range(48),'exam':range(24),'transfer':range(24)}
OFFSET = {'train':0,'exam':48,'transfer':72}


def bits(row):
    return sum(int(a)<<i for i,a in enumerate(row))


def scenario(n, t):
    """Simulator only. No distribution or source identifiers enter the bids."""
    if type(n) is not int or n<0 or type(t) is not int or t not in range(6):
        raise ValueError('invalid series or period')
    source = Random(f'hb-source-{1292+n//4}').sample(range(4),4)[n%4]
    step = t//2 if 72 <= n//4 < 96 or n//4 >= 104 else t//3
    kind = (source+step)%4
    world = lab.WORLDS[kind]
    receipt, validity = ((4,4),(2,4),(4,2),(4,3))[kind]
    d = Random(f'hb-demand-{n}').sample((1,1,2,4),4)
    for k in range(t):
        j = d.index(4)
        i = Random(f'hb-shift-{n}-{k}').choice([a for a in range(4) if d[a]==1])
        d[i],d[j] = d[j],d[i]
    return world, tuple(d), receipt, validity


def limit(group,t):
    return 4*(1+((Random(f'hb-budget-{1000+group}').randrange(2)+t//2)%2))


def seed_of(n):
    return FIRST+6*n if n<384 else 49000+6*(n-384)


def direction(seed,w):
    return Random(f'gg2-need-{seed}-{w}').randrange(2)


@dataclass(frozen=True)
class Student:
    root: int
    lessons: tuple
    arm: str | None = None
    history: tuple = ()
    overlay: tuple = (None,None)
    series: int | None = None


def _root(n,root):
    if (type(n) is not int or n<0 or root is not None
            and (type(root) is not int or root<1)):
        raise ValueError('invalid series or FT start')
    return seed_of(n) if root is None else root


def start(copies,n,*,root=None):
    root = _root(n,root)
    school = ft.bind(copies[root%2],['hb-intro',root])
    words = go.gk.schedule(root,True)[1]
    return Student(root,tuple(gg.paid(school,root,'both',w,i//3,i) for i,w in enumerate(words)),series=n)


class Room:
    """One immutable simulator episode, with local caches of identical paid FT actions."""
    def __init__(self,copies,n,t,head,model,*,root=None,situation=None):
        root = _root(n,root)
        self.series = n
        self.root = root
        self.seed = seed = root+t
        self.t, self.head, self.model = t, tuple(head), model
        default = scenario(n,t)
        self.world,self.demand,receipt,self.validity = default if situation is None else situation
        if (self.world not in lab.WORLDS or type(self.demand) is not tuple
                or any(type(c) is not int for c in self.demand) or sorted(self.demand)!=[1,1,2,4]
                or any(type(c) is not int or not 0<=c<=5 for c in (receipt,self.validity))):
            raise ValueError('invalid classroom situation')
        self.school = ft.bind(copies[seed%2],['hb-session',seed])
        self.teacher = ft.bind(copies[root%2],['hb-lessons',seed])
        self.offers = ()
        if self.world!='absent':
            # GO uses 100000+3*root+index for donor training. Stride six
            # reserves six disjoint donors for each of our recipients.
            giver = go.donor(copies[(100000+3*seed)%2],root,self.world,3*t,head,{})
            self.offers = (giver.weights[0][1],)
        self.owner = pin(encode(['hb-owner',seed]))[:16]
        self.order = go.gk.order(self.demand)
        self.recommend = None if not self.offers else bits(self.offers[0][WORDS.index(w)]<0 for w in self.order)
        self.readings = {}
        self.issued = {}
        self.closed = set()
        self._lock = Lock()
        self.cases = []
        for j,(w,case) in enumerate(go.cases(seed,self.demand)):
            if direction(seed,w)!=direction(root,w):
                case = replace(case,hot=1-case.hot,sizes=case.sizes[::-1])
            rng = Random(f'hb-use-{seed}-{j}')
            seen = rng.randrange(5)<receipt
            vote = None if self.recommend is None else (self.recommend>>j)&1
            truth = tuple(rng.randrange(5)<(self.validity if a==vote else 3) for a in (0,1))
            self.cases.append(replace(case,truth=truth,visibility=((seen,)*5,)*2))

    def _check(self,student,arm):
        if (type(student) is not Student or type(student.root) is not int or student.root!=self.root
                or type(student.series) is not int or student.series!=self.series
                or type(arm) is not str or arm not in ARMS[:-2]
                or student.arm!=(arm if self.t else None)
                or type(student.history) is not tuple or len(student.history)!=self.t
                or type(student.lessons) is not tuple or not 6<=len(student.lessons)<=6+2*self.t
                or (not self.t%2 and student.overlay!=(None,None))):
            raise ValueError('foreign or stale student')

    def menu(self,student,arm,models):
        self._check(student,arm)
        counts = tuple(sum(w==word for w,_,_ in student.lessons) for word in WORDS)
        offers = () if arm in ('own','local','matched') else self.offers
        state = gs.State(lab.values(list(self.head),student.lessons),counts,offers,self.demand)
        options = hb.shortlist(state,self.model)
        memory = arm if arm in ('short','blind') else 'adaptive'
        short,rates = hb.forecast(student.history,memory)
        values = tuple(p.value for p in options)
        if not self.t%2 and arm in ('joint','equal','nowait','short','blind'):
            values = hb.corrected(state,options,rates,models[memory],nowait=arm=='nowait')
        quote = gy.Rates(self.owner,tuple((p.cost,v) for p,v in zip(options,values,strict=True)))
        menu = hb.Menu(state,options,quote,self.revision(student,arm))
        with self._lock:
            if arm in self.closed:
                raise ValueError('classroom already settled')
            self.issued[quote.owner,arm] = menu
        return menu,rates[2],short

    def revision(self,student,arm):
        return pin(encode([self.school.revision,self.teacher.revision,self.head,self.model,self.offers,self.demand,
                           student.lessons,student.overlay,arm,
                           [(r.report.seen,r.report.counts,r.agrees) for r in student.history]]))

    def buy(self,menu,ledger,ticket,student,arm,*,all_options=False):
        self._check(student,arm)
        with self._lock:
            if type(menu) is not hb.Menu or self.issued.get((self.owner,arm)) is not menu:
                raise ValueError('unissued or stale classroom')
            p = menu.purchase(ledger,ticket,self.model,self.revision(student,arm),all_options=all_options)
            del self.issued[self.owner,arm]
            self.closed.add(arm)
        host = lab.Host(self.teacher,self.root,self.head,student.lessons,menu.state)
        final,slot,paid = lab.transact(host,menu.state,self.model,p,{})
        personal = student.lessons+paid
        own = lab.values(list(self.head),personal)
        proposal = None if slot is None else menu.state.proposal(slot)
        if final!=gs.Layer(own,slot,proposal).apply():
            raise ArithmeticError('different GS decision')
        # An acquisition lasts until replaced or the end of this window.
        # Apply each new personal lesson under the existing acquisition.
        layer = gs.Layer(menu.state.local,*student.overlay).learn(own)
        if slot is not None:
            layer = gs.Layer(own,slot,proposal)
        removed = (layer.withdraw(layer.slot) if layer.slot is not None else layer).apply()
        rebuild = tuple(gg.gg.score(list(self.head),tuple(r for r in personal if r[0]==w),w)
                        for w in WORDS)
        if removed!=rebuild:
            raise ArithmeticError('personal learning lost')
        active = layer.apply()
        mean = tuple(hb.rounded(a+b,2) for a,b in zip(active,own,strict=True))
        overlay = (None,None) if self.t%2 else (layer.slot,layer.proposal)
        charge = [KINDS.index(p.kind),p.index,p.cost,-1 if slot is None else slot]
        return charge, replace(student,arm=arm,lessons=personal,overlay=overlay), (active,mean,removed)

    def use(self,values):
        job = lab.job(values,self.demand)
        actions = go.gm.Head.restore(job[0].encode(),job[1]).solve([(w,(1,)) for w in self.order])
        if list(actions)!=[int(values[WORDS.index(w)]<0) for w in self.order]:
            raise ArithmeticError('changed projection')
        counts,seen,hits = [],[],[]
        for j,a in enumerate(actions):
            if (j,a) not in self.readings:
                c = self.cases[j]
                self.readings[j,a] = gg.apply(self.school,gg.roles(self.seed)[c.anchor],c,gg.ACTIONS[a],True)
            actual,visible = self.readings[j,a]
            hits.append(actual)
            counts.append(visible)
            seen.append(self.cases[j].visibility[a][0])
        decision = bits(actions)
        agrees = None if self.recommend is None else 255^(decision^self.recommend)
        feedback = hb.Feedback(hb.gu.Report(tuple(seen),tuple(counts)),agrees)
        return job, list(actions), feedback, [decision,sum(hits)]

    def record(self,arms):
        outcomes = [''.join(str(self.readings.get((j,a),('-',))[0]) for j in range(8)) for a in (0,1)]
        return [self.seed,self.world,self.demand,self.validity,bits(c.visibility[0][0] for c in self.cases),
                self.recommend,outcomes,arms]


def train_one(copies,n,head,model):
    student = start(copies,n)
    for t in range(6):
        room = Room(copies,n,t,head,model)
        menu,*_ = room.menu(student,'flex',None)
        if t%2==0:
            credit = limit(n//4,t)//4
            samples = hb.sample(menu.state,menu.options,credit,student.history)
            slots = [-1]+[i for i,p in enumerate(menu.options) if p.cost==credit]
            draw = Random(f'hb-choice-{n}-{t}').randrange(len(slots))
            choice = (slots[draw],)
            visible = 0
        else:
            choice = gy.order((menu.quote,),credit)
        ledger = gy.Budget((menu.quote,),credit,choice)
        paid,student,views = room.buy(menu,ledger,ledger.grants[0],student,'flex')
        credit -= ledger.close()
        _,_,feedback,_ = room.use(views[0])
        visible += sum(feedback.report.counts)
        student = replace(student,history=student.history+(feedback,))
        if t%2:
            yield (samples,draw,visible),[paid[2],credit]


def allocate(arm,quotes,balance,matched):
    if arm=='local':
        return (-1,)*4
    if arm=='matched':
        return tuple(-1 if not price else next(j for j,(cost,_) in enumerate(q.bids) if cost==price)
                     for q,price in zip(quotes,matched,strict=True))
    if arm=='equal':
        return tuple(gy.order((q,),b)[0] for q,b in zip(quotes,balance,strict=True))
    return gy.order(quotes,sum(balance))


def group_run(copies,split,index,group,head,model,models,jobs,expected):
    first = tuple(start(copies,4*group+i) for i in range(4))
    pupils = {arm:first for arm in ARMS[:-2]}
    balances = {}
    for t in range(6):
        cap = limit(group,t)
        rooms = [Room(copies,4*group+i,t,head,model) for i in range(4)]
        rows = [[] for _ in rooms]
        for arm,students in pupils.items():
            if not t%2:
                balances[arm] = (cap//4,)*4
            balance = balances[arm]
            menus = [room.menu(s,arm,models) for room,s in zip(rooms,students,strict=True)]
            quotes = tuple(m.quote for m,_,_ in menus)
            choices = allocate(arm,quotes,balance,[r[0][2] for r in rows] if arm=='matched' else None)
            ledger = gy.Budget(quotes,sum(balance),choices)
            updated,charges = [],[]
            for room,row,args,ticket,s in zip(rooms,rows,menus,ledger.grants,students,strict=True):
                m,pred,short = args
                charge,s,views = room.buy(m,ledger,ticket,s,arm)
                charges.append(charge[2])
                for i,v in enumerate(views if arm=='joint' else views[:1]):
                    job,actions,feedback,result = room.use(v)
                    jobs.append(job)
                    expected.append(actions)
                    if i==0:
                        updated.append(replace(s,history=s.history+(feedback,)))
                    row.append(charge+result+[pred,short])
            spent = ledger.close()
            if spent!=sum(charges) or arm=='matched' and charges!=[r[0][2] for r in rows]:
                raise ArithmeticError('unmatched payment')
            balances[arm] = (tuple(b-c for b,c in zip(balance,charges,strict=True))
                             if arm=='equal' else (sum(balance)-spent,))
            if min(balances[arm])<0:
                raise ArithmeticError('overspent')
            pupils[arm] = tuple(updated)
        desks = [room.record([r[0],*r[3:],*r[1:3]]) for room,r in zip(rooms,rows,strict=True)]
        yield [split,index,t,cap,desks]


def receipts(report):
    if report['schema']!='vw-classroom-1' or tuple(report['arms'])!=ARMS:
        raise ValueError('unexpected classroom report')
    for split,group,t,_,desks in report['rows']:
        for owner,desk in enumerate(desks):
            _,_,price,_,_,right,*_ = desk[-1][0]
            yield f'hb-{split}-{group}-{t}-{owner}',price>0,price,right


def summarize(rows,split):
    totals = [[0]*12 for _ in ARMS]
    pairs = {}
    acquisition = [0]*5
    for name,g,t,_,desks in rows:
        if name!=split:
            continue
        scores = pairs.setdefault(g,[0]*len(ARMS))
        for _,_,demand,q,_,recommend,outcomes,arms in desks:
            rare = bits(n==1 for n in demand for _ in range(n))
            local = arms[8][4]
            for i,(kind,_,price,slot,decision,right,pred,short) in enumerate(arms):
                scores[i] += right
                r = totals[i]
                r[0] += right
                r[1] += price
                r[2] += int(kind==0)
                r[3] += int(slot!=-1)
                r[4] += int(kind==4 and slot==-1)
                for j in range(8):
                    before,after = (x>>j & 1 for x in (local,decision))
                    hits = int(outcomes[after][j])
                    r[5] += hits*((rare>>j)&1)
                    if before==after:
                        r[6] += hits
                    else:
                        r[7] += int(outcomes[before][j])
                        r[8] += hits
                        r[9] += 1
                r[10] += short
                if recommend is not None and t>=(3 if split=='exam' else 2):
                    r[11] += (pred-20*q)**2
            if arms[0][3]!=-1:
                diff = arms[0][5]-arms[-1][5]
                acquisition[0] += diff
                acquisition[1+(diff<0)] += diff!=0
                acquisition[3] += max(diff,0)
                acquisition[4] += max(-diff,0)
    def contrast(x,y):
        d = sorted(s[ARMS.index(x)]-s[ARMS.index(y)] for s in pairs.values())
        return [sum(d),sum(v>0 for v in d),sum(v<0 for v in d),sum(d[:-2]),min(d),max(d)]
    rivals = ('flex','equal','local','mean','matched','own')
    diffs = {a:contrast('joint',a) for a in (*rivals,'nowait','blind','short','withdrawn')}
    baseline = {a:contrast('flex',a) for a in ('local','own')}
    def win(d):
        return d[0]>0 and d[1]>d[2]
    targets = dict(HB=all(map(win,baseline.values())),
                   HF=all(win(diffs[a]) for a in ('flex','nowait')),
                   HJ=all(win(diffs[a]) for a in ('blind','short')) and totals[0][5]>=totals[4][5],
                   HN=all(win(diffs[a]) for a in rivals) and min(diffs[a][3] for a in ('flex','equal'))>0)
    return dict(totals=totals,baseline=baseline,group_deltas=diffs,imports=acquisition,targets=targets)


def run(train=GROUPS['train'],exam=GROUPS['exam'],transfer=GROUPS['transfer'],*,development=False):
    if type(development) is not bool:
        raise ValueError('invalid development flag')
    selected = {k:gg.validate(x,GROUPS[k]) for k,x in zip(GROUPS,(train,exam,transfer),strict=True)}
    def group(split,i):
        if development:
            if i>=4:
                raise ValueError('limited development block')
            return 96+4*tuple(GROUPS).index(split)+i
        return OFFSET[split]+i
    copies,head,model = gg.hosts(),lab.gg2(),prior.load()
    protected = [gg.fz.protected(h) for h in copies]
    training = [r for i in selected['train'] for k in range(4)
                for r in train_one(copies,4*group('train',i)+k,head,model)]
    models = hb.learn([row for row,_ in training])
    if protected!=[gg.fz.protected(h) for h in copies]:
        raise ArithmeticError('changed original during training')
    copies = gg.hosts()
    jobs,expected = [],[]
    rows = [r for split in ('exam','transfer') for i in selected[split]
            for r in group_run(copies,split,i,group(split,i),head,model,models,jobs,expected)]
    actions = go.validate(go.isolated(jobs),len(jobs))
    # Order here is by decision batch, then owner. A joint job is followed
    # immediately by its mean and withdrawal checks.
    positions = [base+3*i for base in range(0,len(jobs),4*len(ARMS)) for i in range(4)]
    alone = go.validate(go.isolated([jobs[i] for i in positions]),len(positions))
    if actions!=expected or alone!=[expected[i] for i in positions]:
        raise ArithmeticError('isolated decisions diverged')
    if protected!=[gg.fz.protected(h) for h in copies]:
        raise ArithmeticError('changed original during exam')
    results = {split:summarize(rows,split) for split in ('exam','transfer')}
    passed = all(result['targets'][k] for result in results.values() for k in ('HF','HJ','HN'))
    return dict(schema='vw-classroom-1',published=0,development=development,gg2=go.gk.HEAD_ID,
                gs=prior.REFERENCE,training=training,models=models,arms=ARMS,kinds=KINDS,
                fields=['kind','activity','price','import','actions','right','trust','short'],
                metrics=['right','paid','skip','imports','rejected','rare','kept','lost','new',
                         'changed','short','squared'],rows=rows,summary=results,passed=passed,
                replay=pin(encode(actions)),isolated=pin(encode(alone)))


if __name__=='__main__':
    if sys.argv[1:]:
        raise SystemExit('no arguments expected')
    print(encode(run()).decode())
