from contextlib import closing
from dataclasses import replace
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from scripts import sources11fs as s
from vibeweights.sources11fs import Estimate, Journal, Offer, buy, calibrate


class SourceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p,state,_ = s.fg.fa.history('stable',216)
        cls.case, = s.fg.notices(216,'routine',p,state)
        cls.parent = p
        cls.names = ('first','second')
        cls.basis = s.fg.open_case(p,cls.case)
        cls.policy = s.Reliability((8,8), (('first',(8,0,0,8)),))
        cls.event = s.Event('first','one',11,False)

    def journal(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        j = Journal(Path(tmp.name)/'db', self.basis, self.policy)
        self.assertEqual(j.create(), self.basis)
        return j

    def test_exact_value_of_information_and_price(self):
        # At 4:1 the two actions tie. Perfect information saves 4/5 per use.
        p = Estimate(Fraction(4,5), 5, Fraction(1,2), 1, 0)
        self.assertEqual(p.gain(), 2)
        self.assertEqual(p.margin(), 0)
        self.assertEqual(replace(p,hit=0,false_alarm=0).gain(), 0)
        self.assertEqual(replace(p,available=0).gain(), 0)
        a,b = [Offer(self.names,(False,True),x) for x in (2,1)]
        self.assertEqual(buy([a,b],[p,p]), {1})
        self.assertEqual(buy([a,b],[p,p],True), {0})
        with self.assertRaises(ValueError):
            replace(a,price=True)
        with self.assertRaises(ValueError):
            replace(a,votes=(1,False))

    def test_no_unpurchased_answers_and_no_future_feedback(self):
        o = Offer(self.names, (True,False), 1)
        history = [[]]
        model = calibrate(history, self.names)
        with self.assertRaises(ValueError):
            calibrate([[(o,True,10,False,True)]], self.names)
        history[0].append((o,True,12,True,None))
        self.assertEqual(model(o).p, Fraction(1,2))
        after = calibrate(history, self.names)(o)
        self.assertGreater(after.p, model(o).p)
        self.assertLess(after.available, model(o).available)
        self.assertEqual(calibrate(history+[[]]*4, self.names)(o), model(o))

    def test_only_missing_starts_and_overlap(self):
        history = {'value':[], 'conflict':[]}
        for v in [[None,None],[False,True]]+[[None,None]]*4+[[True,False]]:
            score = s.batch([(self.parent,self.case,v,False,1,True,6,None)], self.names, history)
            if v == [None,None]:
                self.assertEqual(score['overall'], [0,0,6,0,0,0])
        self.assertEqual(score['recent'][0],6)
        self.assertEqual(score['overall'][2],6)
        self.assertEqual(s.observe(self.parent,self.case,self.names,(True,True),True),
                         (True,None))

    def test_counterfactual_paid_reply_only_changes_bought_arm(self):
        def replay(reply):
            return s.batch([(self.parent,self.case,[False,True],False,1,True,6,reply)],
                           self.names, {'value':[], 'conflict':[]})
        yes,no = replay(True),replay(False)
        for k in yes:
            if k in ('value','conflict'):
                self.assertEqual(yes[k],[6,0,0,1,1,0])
                self.assertEqual(no[k],[0,0,6,1,1,0])
            else:
                self.assertEqual(yes[k],no[k])

    def test_checkpoint_loss_retraction_and_stale_writer(self):
        j = self.journal()
        old = j.append(j.read(),self.event)
        released = j.append(old,s.Event('first','two',12,None,'one'))
        with closing(j.connect()) as db,db:
            db.execute('DELETE FROM checkpoints')
        self.assertEqual(j.read(),released)
        with self.assertRaisesRegex(ValueError,'stale'):
            j.append(old,s.Event('first','three',13,False))
        with self.assertRaises(ValueError):
            j.append(released,s.Event('second','late',11,False))
        with self.assertRaisesRegex(ValueError,'binding'):
            Journal(j.path,self.basis,replace(self.policy,prior=(0,8))).read()
        with closing(j.connect()) as db,db:
            db.execute('DELETE FROM events WHERE rev=2')
        with self.assertRaisesRegex(ValueError,'unconfirmed'):
            j.read()

    def test_failed_publication_is_atomic(self):
        for table,command in [('events','INSERT'),('head','UPDATE')]:
            j = self.journal()
            with closing(j.connect()) as db, db:
                db.execute(f'CREATE TRIGGER skip BEFORE {command} ON {table} BEGIN SELECT RAISE(IGNORE); END')
            with self.assertRaises(ValueError):
                j.append(j.read(),self.event)
            self.assertEqual(j.read(),self.basis)
            with closing(j.connect()) as db:
                self.assertEqual(db.execute('SELECT count(*) FROM events').fetchone(),(0,))

    def test_checkpoint_injection_and_unconfirmed_suffix(self):
        j = self.journal()
        expected = j.append(j.read(),self.event)
        fake = self.basis.advance(0,replace(self.event,agrees=True))
        with closing(j.connect()) as db,db:
            db.execute("INSERT INTO events VALUES(2,?)",(b'bad',))
        self.assertEqual(j.read(),expected)
        with closing(j.connect()) as db,db:
            db.execute('UPDATE checkpoints SET body=? WHERE rev=1',(fake.pack(),))
        with self.assertRaisesRegex(ValueError,'unconfirmed'):
            j.ask(self.parent,s.ep.SCOPE,s.ep.ROOTS[self.case.world],self.case.cue)
