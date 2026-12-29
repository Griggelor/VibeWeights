"""Numerical treatment can order paid requests but never assign a class."""
from unittest import TestCase
from scripts import transfer11fv as lab
from vibeweights.transfer11fv import Review, similarity


class PrototypeTests(TestCase):
    def setUp(self):
        self.public,self.teacher,self.vectors,_ = lab.fu.group(113700)
        self.plan = lab.fd.inventory(self.public)

    def test_numeric_evidence_is_not_a_correction(self):
        actor, bonus, reserved, read = lab.prepare(self.public,self.plan,self.vectors,'fv')
        w, = actor.schedule
        self.assertEqual(self.teacher['words'][w],'ambiguous')
        self.assertIsNotNone(actor.router.route(w)[0])
        self.assertLessEqual(read,reserved)
        with self.assertRaisesRegex(ValueError,'prefix'):
            actor.freeze({},(),screen=False,bonus=False)
        q = actor.next_question()
        self.assertEqual(q.item,w)
        self.assertIsNotNone(actor.router.route(w)[0])
        actor.answer(q,'ambiguous')
        self.assertIsNone(actor.router.route(w)[0])

    def test_price_and_independent_views(self):
        class Meter(dict):
            def __init__(self, rows):
                super().__init__(rows)
                self.seen = []
            def __getitem__(self,key):
                self.seen.append(key)
                return super().__getitem__(key)
        paths = {}
        for name in lab.ARMS:
            meter = Meter(self.vectors)
            actor, hints, reserved, count = lab.prepare(self.public,self.plan,meter,name)
            self.assertEqual(len(meter.seen),count)
            self.assertEqual(len(set(meter.seen)),count)
            self.assertLessEqual(count,reserved)
            paths[name] = (meter.seen,sorted(hints.values()),actor.log)
        self.assertEqual(paths['fv'],paths['swap'])
        self.assertEqual(paths['local'][0],[])
        self.assertEqual(paths['repeat'][0],[])
        self.assertEqual(set(paths['target_full'][0]),set(self.plan['full']))
        self.assertLess(set(paths['fv'][0]),set(self.plan['full']))
        self.assertGreater(sum(paths['fv'][1]),0)

    def test_answers_are_only_requested_on_the_paid_path(self):
        calls = []
        class Receipts(dict):
            def __getitem__(self,w):
                calls.append(w)
                return super().__getitem__(w)
        teacher = {k:Receipts(v) for k,v in self.teacher.items()}
        trained = lab.teach(self.public,teacher,self.vectors,{'eleven':11})
        prefix = lab.fd.prefix(self.public['pool'],lambda i,q:self.public['paid'][i])
        expected = [r.question.item for r in prefix.log]
        for name in lab.ARMS:
            row = trained['results']['eleven'][name]
            self.assertEqual(row['price'],[11,99,33])
            expected.extend(row['path'])
        self.assertEqual(calls,expected)

    def test_shorter_path_and_repeated_tuition(self):
        p,t,v,_ = lab.fu.group(113785)
        wrong = lab.distort(p,v)
        with self.assertRaisesRegex(ArithmeticError,'unequal tuition'):
            lab.teach(p,t,wrong,{'calls':12})
        clean, fault = lab.pair(p,t,v)
        self.assertEqual(set(clean['exceptions']['calls']),set(lab.ARMS))
        self.assertEqual(set(fault['exceptions']['calls']),set(lab.ARMS)-{'target_full'})
        for view in (clean,fault):
            for b in ('bits','calls'):
                self.assertEqual(view['results'][b],view['results']['eleven'])

    def test_view_and_invalid_direction(self):
        altered = lab.distort(self.public,self.vectors)
        self.assertEqual(sum(v!=altered[k] for k,v in self.vectors.items()),2)
        with self.assertRaises(ValueError):
            similarity([0,0],[1,1])
        for before in (self.vectors,altered):
            review = Review(**self.public['pool'])
            with self.assertRaises(ValueError):
                review.freeze(before,[],screen=True,bonus=False)
