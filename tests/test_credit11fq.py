"""Replayed purchases cannot buy replies. Predict before evaluating the controls."""
from copy import deepcopy
from unittest import TestCase
from unittest.mock import patch

from scripts import credit11fq as study
from vibeweights.outcome11fk import Audit, SCALE, WIDTH
from vibeweights.assess11fa import pin


class Credit(TestCase):
    def test_exact_restore_without_teacher_or_unselected_controls(self):
        old,extra,training,_ = study.load()
        with patch.object(study.fk.fa,'perform',side_effect=AssertionError('purchase')), \
                patch.object(study.fk.ff,'evaluate',side_effect=AssertionError('exam')):
            restored,examples = study.restore(old,extra,training[:3])
        self.assertEqual(study.batch(examples),(restored,0))
        self.assertTrue(examples)
        self.assertNotEqual(study.batch(examples,weighted=False)[0],restored)
        self.assertEqual(study.batch(examples,shuffle=True),study.batch(examples,shuffle=True))
        self.assertGreater(study.batch(examples,shuffle=True)[1],0)

    def test_purchase_replay_is_bound_to_the_actual_course(self):
        old,extra,training,_ = study.load()
        for index,replacement in ((4,3),(8,pin(b'other'))):
            changed = deepcopy(training[:1])
            changed[0]['entries'][0][index] = replacement
            with self.assertRaisesRegex(ValueError,'different purchase'):
                study.restore(old,extra,changed)

    def test_permutation_cannot_exchange_actions_or_fill_an_unknown(self):
        # Each action has only one known verdict.
        x = (SCALE,)+(0,)*(WIDTH-1)
        key = pin(b'control')
        rows = [(Audit(0,'keep',3,True,key),x,7),(Audit(1,'teach',6,False,key),x,1),
                (Audit(2,'teach',9,None,key),x,7),(Audit(3,'keep',0,None,key),x,1)]
        original,_ = study.batch(rows)
        self.assertEqual(study.batch(rows,shuffle=True),(original,0))
        self.assertGreater(original.weights[0][0],0)
        self.assertLess(original.weights[2][0],0)
        self.assertEqual(original.weights[1],(0.,)*WIDTH)

    def test_decisions_precede_both_buys_and_no_extra_models_are_bought(self):
        old,extra,_,_ = study.load()
        seed,group = 216,'stable'
        parent,state,_ = study.fk.fa.history(group,seed)
        events = []
        class Arm:
            def __init__(self,name):
                self.name = name
            def choose(self,*args):
                events.append(self.name)
                return self.name
        original = study.fk.fa.perform
        def perform(*args):
            events.append('paid')
            return original(*args)
        with patch.object(study.fk.fa,'perform',side_effect=perform):
            row = study.compare(tuple(map(Arm,('split','matched','split'))),old,extra,
                                seed,group,'routine',parent,state)
        self.assertEqual(events,['split','matched','split','paid','paid'])
        self.assertEqual(row['scores']['split'][0],row['scores']['matched'][0])

    def test_primary_criterion_requires_more_than_two_winning_starts(self):
        def simulate(n):
            for seed in study.TEST:
                for better in study.PLANS:
                    scores = {p:[0,0,0,int(p==better and seed<study.TEST.start+n),0,0,0]
                              for p in study.PLANS}
                    yield dict(seed=seed,choices=[better,'split','split'],scores=scores)
        self.assertFalse(study.passed(simulate(2)))
        self.assertTrue(study.passed(simulate(3)))
        with self.assertRaises(ValueError):
            study.passed([])
