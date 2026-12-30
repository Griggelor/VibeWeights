from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
import unittest

from scripts import choice11ht as lab
from vibeweights.choice11ht import Activity, Proposal, Selector, mixture, project
from vibeweights.transfer11gz import Space


class Choice(unittest.TestCase):
    def setUp(self):
        self.p = (Proposal('left',(3,-1)),Proposal('right',(-3,1),True))
        self.s = Selector(self.p)

    def test_one_observed_bit(self):
        for x,success,expected in [((1,1),True,(1,1)),((-1,1),False,(-1,-1))]:
            s = Selector(self.p)
            ticket = s.issue(self.p,x)
            self.assertEqual(ticket.decision.answer,0)
            self.assertEqual(s.observe(ticket,success),(x,expected[0]))
            self.assertEqual(s.weights,(742188,257813))
            self.assertFalse(s.restarts(self.p))

    def test_ticket_identity_and_retry(self):
        ticket = self.s.issue(self.p,(1,0))
        other = Selector(self.p).issue(self.p,(1,0))
        for bad in (None,other,replace(ticket)):
            with self.assertRaises(ValueError):
                self.s.observe(bad,True)
        with self.assertRaises(ValueError):
            self.s.issue(self.p,(1,0))
        with self.assertRaises(ValueError):
            self.s.observe(ticket,1)
        self.assertEqual(self.s.weights,(1,1))
        self.s.observe(ticket,False)
        self.assertTrue(self.s.restarts(self.p))
        with self.assertRaises(ValueError):
            self.s.observe(ticket,False)

    def test_one_writer(self):
        ticket = self.s.issue(self.p,(1,0))
        def send(i):
            try:
                self.s.observe(ticket,True)
                return 1
            except ValueError:
                return 0
        with ThreadPoolExecutor(4) as pool:
            self.assertEqual(sum(pool.map(send,range(40))),1)

    def test_independent_scaling(self):
        self.assertEqual(self.s.compile(self.p), (0,0))
        self.assertEqual(self.s.compile((replace(self.p[0],row=(300,-100)),self.p[1])),(0,0))
        for bad in (self.p[::-1],self.p[:1],self.p[:1]*2,tuple(replace(p,row=(0,)) for p in self.p)):
            with self.assertRaises(ValueError):
                self.s.compile(bad)
        with self.assertRaises(ValueError):
            mixture(self.p,(True,1))

    def test_projection_creates_direction(self):
        row = project((0,0,0),((1,-1,1),-1))
        self.assertEqual(row,(-41667,41667,-41667))
        self.assertEqual(project(row,((1,-1,1),-1)),row)
        self.assertEqual(project(row,((1,1,1),1)),(13889,97223,13889))
        for label in (True,0,2):
            with self.assertRaises(ValueError):
                project(row,((1,0,1),label))

    def test_recovery_after_long_stability(self):
        for i in range(260):
            ticket = self.s.issue(self.p,(1,0))
            self.s.observe(ticket,ticket.decision.answer==int(i>=250))
            self.assertGreater(min(self.s.weights),0)
            self.assertLessEqual(max(self.s.weights),1000000)
        self.assertTrue(self.s.restarts(self.p))

    def test_no_import_or_zero_contact(self):
        space = Space(((1,-1),(-1,1)))
        model = Activity((((1,1),-1),),(),(0,)*10,space,space)
        self.assertEqual(model.base,(-1,-1))
        with self.assertRaises(ValueError):
            model.issue((0,0))
        self.assertEqual(model.lessons,())
        ticket = model.issue((1,-1))
        self.assertEqual(model.lessons,())
        model.settle(ticket,True)
        self.assertEqual(len(model.lessons),1)

    def test_paid_course(self):
        prepared = lab.prepare(24929,'nonuniform')
        row,job,expected = lab.simulate(24929,'nonuniform','abrupt',prepared,lab.lab.coefficients())
        self.assertEqual(row[4].bit_count(),2)
        self.assertEqual(sorted(len(log[0]) for log in row[5]),[4,12,12,12])
        self.assertEqual(lab.gp.lab.restart([job])[0],[list(map(list,expected))])
        self.assertEqual(len(set(row[-2]))>1,True)

    def test_drift_endpoints(self):
        self.assertEqual(lab.moving((2,0),(0,2),1,4,'gradual'),(4,4))
        self.assertEqual(lab.moving((2,0),(0,2),3,4,'gradual'),(0,8))
        self.assertEqual(lab.moving((2,0),(0,2),0,4,'abrupt'),(2,0))

    def test_start_reuse(self):
        for s in ((),(25056,25056),(True,),(24928,)):
            with self.assertRaises(ValueError):
                lab.run(s)

    def test_change_is_not_a_redraw_of_the_same_rule(self):
        seed = 25110
        initial = lab.hl.rules(seed,'sparse',0)
        end,changed = lab.target(seed,'sparse','gradual',initial)
        self.assertIn('einsatz',changed)
        self.assertEqual(initial['einsatz'],lab.hl.rules(seed,'sparse',1)['einsatz'])
        self.assertEqual({w for w in initial if initial[w]!=end[w]},set(changed))
