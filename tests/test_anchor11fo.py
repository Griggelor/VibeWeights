"""Small paid dialogues and actual independent EK/EL restarts."""
from pathlib import Path
import unittest

from scripts import anchor11fo as lab, lesson11ek
from vibeweights.anchor11fo import AnchorInquiry
from vibeweights.inquiry11ek import Question

SEED = [('red stone one','left'),('red stone two','left'),('red three','left'),
        ('blue four','right'),('blue five','right'),('blue six','right')]


class AnchorTests(unittest.TestCase):
    def session(self,arm,extra):
        # Multiple ordinary questions precede permission to review an anchor.
        offers = ['unseen '+w for w in 'alpha beta gamma delta epsilon zeta eta theta iota'.split()]
        actor = AnchorInquiry(SEED,offers+extra,arm=arm)
        for _ in range(4):
            q = actor.next_question()
            self.assertNotEqual(q.item,'stone')
            actor.answer(q,False if q.kind=='counter' else 'unknown')
        return actor

    def test_partial_support_requires_disjoint_contexts(self):
        for arm in ('target','all'):
            actor = self.session(arm,['stone track train','stone track path'])
            self.assertEqual('stone' in actor.suspicions(),arm=='all')
        actor = self.session('target',['stone track','stone ship'])
        self.assertEqual(actor.suspicions(),{'stone':'separate'})
        self.assertEqual(actor.router.route('stone ship'),('left','selected'))
        actor.answer(actor.next_question(),'ambiguous')
        self.assertEqual(actor.router.route('stone ship'),(None,'unknown'))
        self.assertEqual(actor.router.route('red stone'),('left','selected'))
        self.assertNotIn('stone',actor.suspicions())

    def test_true_conflict_overrides_full_support(self):
        actor = self.session('target',['red blue'])
        self.assertEqual(actor.suspicions(),{'red':'conflict','blue':'conflict'})
        q = actor.next_question()
        self.assertEqual(q.item,'blue')
        actor.answer(q,'right')
        self.assertEqual(actor.router.route('red blue'),(None,'conflict'))
        self.assertEqual(actor.suspicions(),{'red':'conflict'})

    def test_still_pay_for_a_false_alarm(self):
        actor = self.session('target',['stone tree','stone beach'])
        before = actor.router
        q = Question('word','stone')
        price = sum(actor.cost(q))
        self.assertIsNone(actor.next_question(remaining=price-1))
        self.assertEqual(actor.router,before)
        current = actor.next_question(remaining=price)
        self.assertEqual(current,q)
        with self.assertRaises(ValueError):
            actor.answer(q,'ambiguous')
        with self.assertRaises(ValueError):
            actor.answer(current,False)
        actor.answer(current,'left')
        self.assertEqual(actor.router,before)
        self.assertEqual(actor.log[-1].sent+actor.log[-1].received,price)
        self.assertNotIn('stone',actor.suspicions())
        with self.assertRaises(ValueError):
            actor.answer(current,'unknown')

    def test_disagreeing_label_is_not_automatic_reassignment(self):
        actor = self.session('target',['stone beach','stone tree'])
        actor.answer(actor.next_question(),'right')
        self.assertIsNone(actor.router.route('stone')[0])

    def test_reopened_offers_can_change_the_next_question(self):
        actor = self.session('follow',['stone tree alpha','stone tree beta','stone ship'])
        actor.answer(actor.next_question(),'ambiguous')
        q = actor.next_question()
        self.assertEqual(q.item,'tree')
        actor.answer(q,'right')
        self.assertEqual(actor.router.route('stone tree'),('right','selected'))

    def test_equal_tariff_and_restart_on_real_panels(self):
        root = Path(lab.__file__).parent
        for name in ('atelier','hafen'):
            pool,teacher,exam = lesson11ek.split(root,name)
            data = lab.teach(pool,teacher)
            reloaded = lab.worker('assess',{name:[exam,data['models']]})[name]
            self.assertEqual(reloaded,lab.assess(exam,data['models']))
            for arms in data['budgets'].values():
                local,target = arms['local'],arms['target']
                self.assertEqual(local['log'][:4],target['log'][:4])
                self.assertEqual(local['bits'],target['bits'])
                self.assertEqual(local['calls'],target['calls'])
                self.assertEqual(target['log'][4][-1],'separate')
                self.assertEqual(target['log'][4][1],'ambiguous')
                self.assertNotEqual(local['model'],target['model'])
                self.assertEqual(target['model'],arms['all']['model'])
                self.assertEqual(reloaded[target['model']]['score']['old_missed'],0)
                self.assertEqual(reloaded[target['model']]['score']['false'],0)
                self.assertEqual(reloaded[local['model']]['score']['false'],2)

    def test_reject_damaged_model(self):
        pool,teacher,exam = lesson11ek.split(Path(lab.__file__).parent,'ek')
        from scripts.pivot11fd import reply
        raw,row = lab.train(pool,lambda q:reply(teacher,q),'target','bits')
        with self.assertRaisesRegex(ValueError,'unverified'):
            lab.assess(exam,{row['model']:raw.decode()+' '})
