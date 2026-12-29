"""Finite-direction learning, paid probes, change inference and indirect removal."""
from dataclasses import replace
from itertools import product
from unittest import TestCase
from unittest.mock import patch

from scripts import transfer11gz as lab
from vibeweights import transfer11gz as t


class BeliefTest(TestCase):
    def setUp(self):
        self.v = (1,1,1)
        self.space = t.Space(tuple(product((-1,1),repeat=3)))

    def test_vote_and_shift_are_learned_from_receipts(self):
        known = ((self.v,1),)*8
        self.assertEqual(self.space.estimate(known).row,(2,2,2))
        self.assertEqual(self.space.estimate(known+((self.v,-1),)).conflicts,1)
        conflict = self.space.estimate(((self.v,1),(self.v,-1)))
        self.assertEqual((conflict.count,conflict.row),(8,(0,0,0)))
        self.assertIsNone(self.space.update(known,known,(self.v,))[1])
        new,cut = self.space.update(known,((self.v,-1),)*4,(self.v,))
        self.assertEqual((new.row,cut),((-2,-2,-2),0))
        for bit,correct in product((0,1),(False,True)):
            decision = t.Decision(self.v,bit)
            self.assertEqual(decision.observe(correct),(self.v,(-1)**(bit+int(not correct))))

    def test_actual_split_not_fixed_first_or_lowest_margin(self):
        known = ((self.v,1),)
        different = (-1,-1,1)
        self.assertEqual(self.space.ask(known,(),(self.v,different)),different)
        self.assertEqual(self.space.ask(known,(),(different,self.v)),different)
        self.assertEqual(self.space.ask((),(),(self.v,different)),self.v)
        self.assertEqual(self.space.estimate(known,(self.v,different)),
                         self.space.estimate(known,(different,self.v)))
        self.assertEqual(self.space.estimate(known,(self.v,)),
                         self.space.estimate(known,((11,2,7),)))

    def test_pluggable_directions_and_invalid_entries(self):
        other = t.Space(((2,1,-1,0),(-2,1,1,1)))
        self.assertEqual(other.estimate((((1,0,0,0),1),)).row,(2,1,-1,0))
        for bad in ((),[self.v],(self.v,self.v),(self.v,(1,1)),((0,0),)):
            with self.assertRaises(ValueError):
                t.Space(bad)
        self.space.estimate(((self.v,1),),(self.v,))
        for obs,rows in [(((self.v,True),),()),((),((True,1,1),)),((),[self.v])]:
            with self.assertRaises(ValueError):
                self.space.estimate(obs,rows)
        with self.assertRaises(ValueError):
            self.space.ask((),(),((1,1),))

    def test_route_training_charges_only_the_chosen_market(self):
        events = []
        class Logged(dict):
            def __getitem__(self,key):
                events.append(key)
                return super().__getitem__(key)
        data = lab.gp.materials(24512)
        h = lab.history(data)
        offers = Logged(lab.packets(24512,'shared',data))
        first,x = lab.inspect(lab.begin(data,offers),h,offers)
        self.assertEqual(len(events),2)
        self.assertTrue(all(data[2][k]==8 for _,k in events))
        for choice,n in ((False,2),(True,8)):
            end,log,path = lab.course(data,first,h,offers,choice)
            self.assertEqual(len(events),n)
            self.assertEqual(end.costs,(0,10-n,n,0))
            self.assertEqual(len(bytes.fromhex(path)),10-n)
            self.assertEqual(sum(map(len,log.values())),24-n)
        self.assertEqual(len(set(events)),8)
        row = (x,True,12,24)
        self.assertEqual(t.fit(iter((row,))),(0,)*8)
        for sample in ((x,0,0,24),(x,False,-1,24),(x,True,25,24)):
            with self.assertRaises(ValueError):
                t.fit([sample])
        self.assertFalse(t.purchase(x,(0,)*8))

    def test_shared_ancestry_and_local_lessons_survive_removal(self):
        a,b = ('A',t.Head.build({'w':self.v})),('B',t.Head.build({'w':(-1,1,-1)}))
        parent = t.Pupil('first',(('w',self.v,1),),('A','B'))
        second = t.Pupil('last',(('w',(1,-1,1),-1),),('first','A'))
        graph = t.Lineage((a,b),(parent,second))
        pure = t.Lineage((a,b),(parent,replace(second,parents=('first',))))
        self.assertEqual(graph.compile(self.space,('w',)),pure.compile(self.space,('w',)))
        revised = graph.withdraw('A')
        expected = t.Lineage((b,),(replace(parent,parents=('B',)),replace(second,parents=('first',))))
        self.assertEqual(revised.compile(self.space,('w',)),expected.compile(self.space,('w',)))
        self.assertEqual(revised.withdraw('B'),graph.withdraw('B').withdraw('A'))
        self.assertEqual(graph.removed,())
        for key in ('A','absent','last'):
            with self.assertRaises(ValueError):
                revised.withdraw(key)
        with self.assertRaises(ValueError):
            t.Lineage((a,b),(second,parent))

    def test_actual_study_restarts_and_aborts_on_different_application(self):
        args = ([24512],[24640],[24736],[24832])
        result = lab.run(*args)
        self.assertEqual([len(result[k]['rows']) for k in ('primary','change','second')],[5,2,2])
        self.assertEqual(len(result['teaching']),5)
        for row in result['primary']['rows']:
            self.assertEqual(len(row[-1]),2*len(lab.ARMS))
            self.assertEqual(row[-1][-2:],row[-1][20:22] if row[4] else row[-1][22:24])
        with patch.object(lab.gp.lab,'restart',return_value=([],'')),self.assertRaises(ArithmeticError):
            lab.run(*args)
        with self.assertRaises(ValueError):
            lab.run([24640],*args[1:])
