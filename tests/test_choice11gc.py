"""Small end-to-end trials with the real frozen models and independent limits."""
from dataclasses import replace
import json
from unittest import TestCase
from unittest.mock import patch

from scripts import choice11gc as lab, pool11gc as pooled
from vibeweights import choice11gc as gc
from vibeweights.assess11fa import Case, pin
from vibeweights.shared11ff import Offer


def offer(key):
    case = Case('yard',key,'one','two',3,5,'pending',1,False,0.,0.)
    return Offer(case,'keep',(('check',1.),('teach',2.)))


class Learner(TestCase):
    def test_instruction_and_rotated_targets_without_history(self):
        data = lab.train([704])
        self.assertEqual(len(data['training']),16)
        n = sum(r[-1] for r in data['training'])
        self.assertEqual(sum(v['n'] for v in data['stats'].values()),n)
        self.assertNotEqual(data['heads'][0],data['heads'][1])
        for raw in data['heads']:
            raw = raw.encode()
            self.assertEqual(set(json.loads(raw)),{'schema','scale','weights'})
            self.assertEqual(gc.Head.unpack(raw,pin(raw)).pack(),raw)
            for changed in (raw+b' ',raw.replace(b'128',b'127',1),b'[]',b'{"weights":[]}'):
                with self.assertRaises(ValueError):
                    gc.Head.unpack(changed,pin(changed))
            with self.assertRaises(ValueError):
                gc.Head.unpack(raw,'0'*64)

    def test_all_unpaid_warnings_and_atomic_judgement(self):
        offers = tuple(map(offer,('q','r','s')))
        school = gc.School()
        args = ('c'*64,offers,3,('teach','check','keep'),('reply',None,'old'))
        ticket = school.open(*args)
        with self.assertRaises(ValueError):
            school.fit()
        school.close()
        for f in (school.close,lambda:school.open(*args),school.fit):
            with self.assertRaises(ValueError):
                f()
        rows = [gc.Audit(ticket.key,i,key,a,y,None if y is None else y=='reply')
                for i,key,a,y,x in ticket.items]
        for wrong in [replace(rows[0],slot=True),replace(rows[0],binding='f'*64),
                      replace(rows[1],correct=True),replace(rows[2],output=None)]:
            with self.assertRaises(ValueError):
                school.settle(ticket.key,(rows[1],wrong))
            self.assertFalse(any(school.samples.values()))
        school.settle(ticket.key,tuple(rows))
        _,stats = school.fit()
        self.assertEqual(stats['check']['labels'],[0,1,0])
        self.assertEqual(stats['teach']['labels'],[0,0,1])
        self.assertEqual(stats['keep']['labels'],[1,0,0])

    def test_empty_ledger_and_unavailable_actions(self):
        school = gc.School()
        school.close()
        with self.assertRaises(ValueError):
            school.fit()
        o = offer('entry')
        for action,out in [('hold',None),('check',''),('keep',None),('teach',1)]:
            with self.assertRaises(ValueError):
                gc.Ticket.bind(0,'e'*64,(o,),1,(action,),(out,))
        for first,plan,left in [(('check',),('teach',),2),(('keep',),('teach',),1),
                                (('hold',),('hold',),0),(('keep',),('keep',),False)]:
            with self.assertRaises(ValueError):
                gc.validate((o,),first,plan,left)

    def test_reject_foreign_demands_and_spending(self):
        for invalid in [True,-1,None,float('inf'),float('nan')]:
            with self.assertRaises(ValueError):
                gc.decide((offer('q'),),(0,),(1.,),('keep',),1,invalid)
        for topics,shares in [((0,),(True,)),((0,),(1.1,-.1)),((0,),(.9,)),((False,),(1.,))]:
            with self.assertRaises(ValueError):
                gc.decide((offer('q'),),topics,shares,('keep',),1,12)
        for bad in [True, -1, 2.5]:
            with self.assertRaises(ValueError):
                gc.decide((offer('q'),),(0,),(1.,),('keep',),bad,12)

    def test_serving_does_not_read_instruction(self):
        original = lab.FILE.__class__.read_bytes
        calls = []
        def check(path):
            calls.append(path.name)
            return original(path)
        with patch.object(lab.FILE.__class__,'read_bytes',check):
            learned,rotated = lab.load()
        self.assertEqual(calls,['model11gc.json'])
        self.assertNotEqual(learned,rotated)


class Joint(TestCase):
    def test_arbitrary_numbers_of_independent_tasks_and_relabeling(self):
        def task(n,left):
            return ((offer('same'),),(0,),(1.,),('keep',),left,n)
        tasks = (task(1,1),task(3,1),task(2,1))
        expected = (('keep',),('teach',),('check',))
        self.assertEqual(gc.pool(tasks),expected)
        self.assertEqual(gc.pool(tasks[::-1]),expected[::-1])
        self.assertEqual(gc.pool((task(0,0),)),(('keep',),))
        for bad in [(),(list(tasks[0]),),([1],)]:
            with self.assertRaises(ValueError):
                gc.pool(bad)

    def test_real_pair_fixed_list_matches_solo_and_every_path_stays_in_budget(self):
        models,heads,predictor = lab.fr.fit.load(),lab.load(),lab.fy.load()[0]
        couple = list(lab.cases([784]))[:2]
        works = []
        def stream(args):
            for i,block in enumerate(lab.traffic(args[0],args[1],args[-2])):
                if i>=args[-1]:
                    self.assertTrue(all(w.committed for w in works))
                yield block
        for args in couple:
            works.append(pooled.Work(models,args,stream(args)))
            with self.assertRaises(ValueError):
                works[-1].apply()
        rows = pooled.pair(tuple(works),heads[0],predictor)
        sums = {sum(row[5][i][7] for row in rows) for i in range(len(pooled.ARMS))}
        self.assertEqual(sums,{sum(row[3]+row[4] for row in rows)})
        for args,row,w in zip(couple,rows,works,strict=True):
            seed,j,g,p,parent,state,kind,t = args
            solo = lab.episode(models,heads,predictor,seed,g,p,parent,state,lab.traffic(seed,j,kind),t)[3]
            for label,ref in [('list','list'),('old_count_fixed','total'),
                              ('old_fy_fixed','predict'),('learn_fy_fixed','equal')]:
                self.assertEqual(row[5][pooled.ARMS.index(label)],solo[ref][:len(lab.fr.FIELDS)])
            with self.assertRaises(ValueError):
                w.apply()
            with self.assertRaises(ValueError):
                w.tasks(heads[0],predictor)

    def test_application_time_and_changed_criterion(self):
        models,heads,predictor = lab.fr.fit.load(),lab.load(),lab.fy.load()[0]
        seed,j,g,p,parent,state,kind,t = next(lab.cases([754]))
        def call(stream,selector=lab.choices):
            return lab.episode(models,heads,predictor,seed,g,p,parent,state,stream,t,selector=selector)
        original = list(lab.traffic(seed,j,kind))
        for stream in (original[:-1],original+[None],original[:2]+[original[2][:-1]]+original[3:]):
            with self.assertRaises(ValueError):
                call(stream)
        def foreign(*args):
            data = lab.choices(*args)
            data['list'] = data['stop']
            return data
        with self.assertRaises(ValueError):
            call(original,foreign)
