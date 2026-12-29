from dataclasses import replace
from itertools import product
import unittest
from unittest.mock import patch

from scripts import initiative11fe as study
from vibeweights.assess11fa import Case, Head
from vibeweights.initiative11fe import Initiative, Opportunity


def option(world, demand=0):
    c = Case(world,'a','left','right',0,max(1,demand),'pending',0,False,0.,0.)
    return Opportunity(c,demand,0)


class InitiativeTests(unittest.TestCase):
    def test_gain_against_answering(self):
        item = option('port')
        # A single nonzero feature (intercept). Ridge with unit shrinkage.
        for gain in (-1, 0, 4):
            h = Initiative.fit([(item, gain)])
            self.assertEqual(h.weights, (gain/2,)+(0.,)*9)
            self.assertEqual(h.choose((item,),1,excluded=frozenset()), (item,) if gain==4 else ())

    def test_exclusion_order_and_budget(self):
        items = (option('a',2), option('b',2), option('c',99))
        h = Initiative((1.,)+(0.,)*9)
        for pool,budget in product((items, items[::-1]), range(4)):
            self.assertEqual(h.choose(pool,budget,excluded=frozenset({items[-1].case.key})),
                             items[:min(budget,2)])
        with self.assertRaises(ValueError):
            h.choose(items*2,1,excluded=frozenset())
        with self.assertRaises(ValueError):
            h.choose(items,True,excluded=frozenset())

    def test_no_phantom_signals(self):
        o = option('a')
        for change in (dict(previous=-1), dict(same_origin=True), dict(status='withdrawn')):
            with self.assertRaises(ValueError):
                replace(o, case=replace(o.case,**change))
        for x in ([], [(o, True)], [(o,-4)], [(o,1)]):
            with self.assertRaises(ValueError):
                Initiative.fit(x)
        with self.assertRaises(ValueError):
            Initiative((float('inf'),)*10)

    def test_actual_questions_and_missing_answers(self):
        seed = 216
        parent,state,_ = study.fa.history('stable',seed)
        original = parent.pack()
        old = Head(((0.,)*12,)*3,(1,1,1))
        head = Initiative((1.,)+(0.,)*9)
        expected = study.fa.notices(seed,'routine',parent,state)
        excluded = {c.key for c in expected}
        with patch.object(study.fa,'exam',side_effect=AssertionError('early exam')), \
                patch.object(study.fa,'request',return_value=None) as request:
            arms,opts,left,record = study.freeze(seed,'stable','routine',parent,state,old,head)
        self.assertEqual(left, 6)
        self.assertTrue(excluded)
        self.assertFalse(excluded.intersection(o.case.key for o in opts))
        self.assertEqual(request.call_count,4*left)
        for call in request.call_args_list:
            self.assertNotIn(call.args[-2].key,excluded)
        scores = study.score(seed,'stable','routine',arms,opts,left,record)
        for name,row in scores.items():
            self.assertEqual(row['missing'],0 if name=='stop' else left)
            self.assertEqual(row['net']-scores['stop']['net'],4*row['caught']-row['lost'])
        self.assertEqual(parent.pack(), original)
        # A retained model paired with the wrong questions must not pass.
        arms['initiative'] = (*arms['stop'][:2],*arms['initiative'][2:])
        changed = study.record(seed,'stable','routine',arms,opts,left)
        with self.assertRaises(ArithmeticError):
            study.score(seed,'stable','routine',arms,opts,left,changed)
        # Replacing a paid negative verdict by a positive one and returning
        # the unchanged model looks self-consistent unless the host pinned it.
        arms['initiative'] = (*arms['stop'][:2], (opts[0].case.key,), (True,))
        with self.assertRaisesRegex(ValueError, 'different frozen trial'):
            study.score(seed,'stable','routine',arms,opts,left,record)

    def test_spent_all_or_already_disputed(self):
        o = option('a')
        for name in study.ARMS:
            h = Initiative((1.,)+(0.,)*9)
            self.assertEqual(study.choose(name,h,(o,),frozenset(),0,1),())
            self.assertEqual(study.choose(name,h,(o,),frozenset({o.case.key}),1,1),())
        with patch.object(study.fa, 'perform') as requests:
            with self.assertRaises(ArithmeticError):
                study.check(1,'stable','fault',None,(o,),frozenset({o.case.key}),2)
            requests.assert_not_called()
        self.assertTrue(set(study.SEEDS).isdisjoint(study.fa.CALIBRATION))
