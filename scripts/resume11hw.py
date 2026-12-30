"""Restart real HB flex classrooms. No completed lesson or application is rerun."""
from dataclasses import replace
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from vibeweights import resume11hw as journal
from vibeweights.assess11fa import encode, pin
if __package__:
    from . import classroom11hb as hb
else:
    import classroom11hb as hb

RECEIPT_FIELDS = frozenset('seed owner offers slot charge lessons active local overlay seen counts agrees actions right'.split())


def require(ok):
    if not ok:
        raise ValueError('inconsistent FT lesson or receipt')


class Course:
    def __init__(self,index):
        require(type(index) is int and 0<=index<=40)
        self.index = index
        self.group = 508+index
        self.roster = tuple((4*self.group+i,48000+24*index+6*i) for i in range(4))
        self.head,self.model = hb.lab.gg2(),hb.prior.load()
        self.copies = hb.gg.hosts()
        self.protected = [hb.gg.fz.protected(h) for h in self.copies]

    def contract(self):
        return encode(dict(schema='vw-resume-1',arm='flex',roster=self.roster,
                           policy=pin(encode([self.head,self.model])),
                           hosts=[h.revision for h in self.copies],
                           caps=[hb.limit(self.group,t) for t in (0,2,4)]))

    def initial(self):
        return tuple(hb.start(self.copies,n,root=root) for n,root in self.roster)

    def intro(self,students):
        return encode([[s.series,s.root,s.lessons] for s in students])

    def teach(self,students,t,opening):
        """One HB period with the original private rooms and shared GY settlement."""
        rooms = [hb.Room(self.copies,n,t,self.head,self.model,root=root) for n,root in self.roster]
        menus = [room.menu(s,'flex',None)[0] for room,s in zip(rooms,students,strict=True)]
        rates = tuple(m.quote for m in menus)
        ledger = hb.gy.Budget(rates,opening,hb.allocate('flex',rates,(opening,),None))
        updated,receipts = [],[]
        for room,old,m,ticket in zip(rooms,students,menus,ledger.grants,strict=True):
            charge,s,views = room.buy(m,ledger,ticket,old,'flex')
            _,_,f,result = room.use(views[0])
            updated.append(replace(s,history=s.history+(f,)))
            receipts.append(dict(seed=room.seed,owner=room.owner,offers=room.offers,
                                 slot=ticket.slot,charge=charge,lessons=s.lessons[len(old.lessons):],
                                 active=views[0],local=views[2],overlay=s.overlay,
                                 seen=f.report.seen,counts=f.report.counts,agrees=f.agrees,
                                 actions=result[0],right=result[1]))
        left = opening-ledger.close()
        require(left>=0 and self.protected==[hb.gg.fz.protected(h) for h in self.copies])
        return tuple(updated),left,encode(dict(t=t,opening=opening,left=left,receipts=receipts))

    def reference(self):
        students = self.initial()
        intro = self.intro(students)
        rows = []
        for t in range(6):
            if not t%2:
                left = hb.limit(self.group,t)
            students,left,body = self.teach(students,t,left)
            rows.append(body)
        return intro,tuple(rows),students

    def _restore_period(self,students,t,opening,body):
        # Check the decision from recorded offers and paid observations only.
        # No Room, donor, FT application, or previous payment is needed here.
        batch = json.loads(body)
        new,quotes = [],[]
        for s,r in zip(students,batch['receipts'],strict=True):
            require(type(r) is dict and r.keys()==RECEIPT_FIELDS)
            seed = s.root+t
            owner = pin(encode(['hb-owner',seed]))[:16]
            require(encode([r['seed'],r['owner']])==encode([seed,owner]))
            world,demand,*_ = hb.scenario(s.series,t)
            offers = tuple(tuple(a) for a in r['offers'])
            require(len(offers)==int(world!='absent'))
            counts = tuple(sum(w==word for w,_,_ in s.lessons) for word in hb.WORDS)
            state = hb.gs.State(hb.lab.values(self.head,s.lessons),counts,offers,demand)
            options = hb.hb.shortlist(state,self.model)
            quotes.append(hb.gy.Rates(owner,tuple((p.cost,p.value) for p in options)))
            slot = r['slot']
            require(type(slot) is int and -1<=slot<len(options))
            plan = options[slot] if slot!=-1 else hb.gs.Plan('skip',-1,None,0,0)
            paid = tuple(tuple(a) for a in r['lessons'])
            require(len(paid)==(2 if plan.kind=='teach' else int(plan.action is not None)))
            for j,(word,action,num) in enumerate(paid):
                require(word==hb.WORDS[plan.index] and action==hb.gg.ACTIONS[hb.gg.ACTIONS.index(plan.action)^j]
                        and type(num) is int and 0<=num<=5)
            personal = s.lessons+paid
            local = hb.lab.values(self.head,personal)
            _,i = hb.gs.execute(state,self.model,plan,paid[0][2] if paid else None,local)
            charge = [hb.KINDS.index(plan.kind),plan.index,plan.cost,-1 if i is None else i]
            layer = hb.gs.Layer(local,*s.overlay) if i is None else hb.gs.Layer(local,i,state.proposal(i))
            overlay = (None,None) if t%2 else (layer.slot,layer.proposal)
            order = hb.go.gk.order(demand)
            active = layer.apply()
            actions = hb.bits(active[hb.WORDS.index(w)]<0 for w in order)
            agrees = None if not offers else 255^(actions^hb.bits(offers[0][hb.WORDS.index(w)]<0 for w in order))
            require(encode([charge,local,active,overlay,actions,agrees])==
                    encode([r[k] for k in ('charge','local','active','overlay','actions','agrees')]))
            report = hb.hb.gu.Report(tuple(r['seen']),tuple(r['counts']))
            visible = sum(report.counts)
            require(type(r['right']) is int and visible<=r['right']<=visible+5*report.seen.count(False))
            feedback = hb.hb.Feedback(report,agrees)
            new.append(replace(s,arm='flex',lessons=personal,overlay=overlay,history=s.history+(feedback,)))
        slots = hb.gy.order(tuple(quotes),opening)
        left = opening-sum(r['charge'][2] for r in batch['receipts'])
        require(left>=0 and slots==tuple(r['slot'] for r in batch['receipts']))
        require(encode(dict(t=t,opening=opening,left=left,receipts=batch['receipts']))==body)
        return tuple(new),left

    def restore(self,intro,rows):
        students = []
        require(len(rows)<=6)
        for (n,root),(_,_,initial) in zip(self.roster,json.loads(intro),strict=True):
            lessons = tuple(tuple(a) for a in initial)
            for i,((word,action,num),w) in enumerate(zip(lessons,hb.go.gk.schedule(root,True)[1],strict=True)):
                require(word==w and action==hb.gg.question(root,w,i//3) and type(num) is int and 0<=num<=5)
            students.append(hb.Student(root,lessons,series=n))
        require(self.intro(students)==intro)
        students = tuple(students)
        left = 0
        for t,body in enumerate(rows):
            students,left = self._restore_period(students,t,left if t%2 else hb.limit(self.group,t),body)
        return students,left

    def advance(self,path,t,*,checkpoint=None):
        def calculate(intro,rows):
            students,left = self.restore(intro,rows)
            opening = left if t%2 else hb.limit(self.group,t)
            updated,rest,body = self.teach(students,t,opening)
            require(self._restore_period(students,t,opening,body)==(updated,rest))
            return body
        return journal.advance(path,self.contract(),t,calculate,checkpoint=checkpoint)


def _worker(index,path,phase):
    course = Course(index)
    stop = 1+index%4

    def interrupt(point):
        if point==phase:
            os._exit(71 if point=='before' else 72)

    if phase=='before':
        for t in range(stop):
            course.advance(path,t)
    if phase in ('before','after'):
        course.advance(path,stop,checkpoint=interrupt)
        raise ArithmeticError('checkpoint missed')
    require(phase=='finish')
    try:
        course.advance(path,stop)
    except journal.StalePeriod:
        pass
    else:
        raise ArithmeticError('paid twice')
    for t in range(stop+1,6):
        course.advance(path,t)


def experiment(path,index):
    course = Course(index)
    contract = course.contract()
    intro,rows,expected = course.reference()
    journal.create(path,contract,course.intro(course.initial()))
    stop = 1+index%4
    exits = []
    for phase,code,length in [('before',71,stop),('after',72,stop+1),('finish',0,6)]:
        cmd = [sys.executable,'-B','-W','error']
        if sys.flags.optimize:
            cmd.append('-O')
        cmd.extend([str(Path(__file__).resolve()),'--worker',str(index),str(path),phase])
        child = subprocess.run(cmd,timeout=60)
        exits.append(child.returncode)
        require(child.returncode==code)
        initial,recorded,tip = journal.read(path,contract)
        require((initial,recorded)==(intro,rows[:length]))
    require(course.restore(initial,recorded)[0]==expected)
    return dict(index=index,stop=stop,exits=exits,stale_rejected=True,contract=json.loads(contract),
                intro=json.loads(initial),rows=[json.loads(r) for r in recorded],tip=tip,
                reference=pin(encode([json.loads(intro),[json.loads(row) for row in rows]])))


def run():
    with TemporaryDirectory() as d:
        groups = [experiment(Path(d)/f'{i}.db',i) for i in range(4)]
    receipts = [r for g in groups for row in g['rows'] for r in row['receipts']]
    summary = dict(decisions=len(receipts),paid=sum(r['charge'][2] for r in receipts),
                   imports=sum(r['charge'][3]>=0 for r in receipts),
                   lessons=sum(len(r['lessons']) for r in receipts),
                   right=sum(r['right'] for r in receipts),seen=sum(sum(r['seen']) for r in receipts))
    return dict(schema='vw-resume-1',published=0,groups=groups,summary=summary)


if __name__=='__main__':
    if len(sys.argv)==5 and sys.argv[1]=='--worker':
        _worker(int(sys.argv[2]),Path(sys.argv[3]),sys.argv[4])
    elif len(sys.argv)==1:
        print(encode(run()).decode())
    else:
        raise SystemExit('unexpected arguments')
