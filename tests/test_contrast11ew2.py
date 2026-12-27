"""Independent relation swaps, receipt checks and transfer controls."""
from dataclasses import replace
from itertools import permutations
import json
import unittest

from scripts import binding11ew as ew
from scripts.contrast11ew2 import pin, run
from scripts.discover11eq import CUE, SCOPE, TOPICS
from vibeweights.binding11ew import restore as replay
from vibeweights.contrast11ew2 import Review, learn, pack, restore


class ReviewTests(unittest.TestCase):
    def setUp(self):
        (parent, _, eq, binding), _ = ew.teach(TOPICS[0], False)
        self.args = (binding, pin(binding), eq, pin(eq), parent)
        self.base = replay(*self.args)
        self.a = Review('ofen kontrolle verlegt', True, 'alpha')
        self.b = Review('ton kontrolle verlegt', True, 'delta')
        self.c = Review('ofen probe verschoben', False, 'alpha')
        self.d = Review('ton probe verschoben', False, 'delta')
        self.model = learn(self.base, (self.a, self.c), (self.b, self.d))

    def test_context_order_and_no_cross_products(self):
        for words in permutations(('kontrolle', 'verlegt', 'brennschale')):
            text = ' '.join(words)
            result, path = self.model.decide(SCOPE, text, CUE)
            if text in ('brennschale kontrolle verlegt', 'kontrolle verlegt brennschale'):
                self.assertEqual((result.answer, path), ('manager', 'confirmed'))
            else:
                self.assertEqual((result.answer, path), (None, 'deferred'))
        for phrase, want in [('probe verschoben', 'rejected'), ('kontrolle verschoben', 'deferred'),
                             ('probe verlegt', 'deferred'), ('inspektion verlegt', 'ew/withheld'),
                             ('kontrolle eventuell verlegt', 'deferred'),
                             ('kontrolle oder probe verlegt', 'deferred'),
                             ('kontrolle verlegt verlegt', 'deferred')]:
            result, path = self.model.decide(SCOPE, 'ton '+phrase, CUE)
            self.assertEqual((result.answer, path), (None, want))

    def test_confirmation_causality(self):
        text = 'ton kontrolle verlegt'
        for checks in ((), (replace(self.b, permit=False),)):
            model = learn(self.base, (self.a,), checks)
            self.assertEqual(model.decide(SCOPE, text, CUE)[1], 'deferred')
        for verdict, path in [(True, 'confirmed'), (False, 'rejected')]:
            model = learn(self.base, (replace(self.a, permit=verdict),),
                          (replace(self.b, permit=verdict),))
            self.assertEqual(model.decide(SCOPE, text, CUE)[1], path)

    def test_invalid_or_dependent(self):
        for a, b in [((self.a,), (replace(self.b, source='alpha'),)),
                     ((self.a,), (replace(self.b, text=self.a.text),)),
                     ((self.a,), (self.d,)), ((self.a, self.a), (self.b,)),
                     ((replace(self.a, permit=1),), ()), ((replace(self.a, source='alien'),), ()),
                     ((self.a, self.c), (replace(self.b, source=self.c.source), self.d))]:
            with self.assertRaises(ValueError):
                learn(self.base, a, b)
        for text in ('ofen probe vertagt', 'ofen probe beendet', 'ofen probe oder',
                     'ofen kontrolle keinesfalls', 'ofen probe nie', 'ofen probe probe',
                     'ofen ton probe', 'ton kontrolle verlegt jetzt', 'kontrolle verlegt',
                     'ofen text verlegt'):
            with self.subTest(text=text), self.assertRaises(ValueError):
                learn(self.base, (replace(self.a, text=text),))

    def test_prior_identity_and_revoke(self):
        for text in ('ton kontrolle beendet versand ausgesetzt', 'wind ofen', 'ofen probe vertagt',
                     'wind regatta', 'ton nicht gut', 'ton revision verschleppt', '', None):
            self.assertEqual(self.model.ask(SCOPE, text, CUE), self.base.ask(SCOPE, text, CUE))
        self.assertIsNone(self.model.ask(SCOPE, 'ton probe verschoben', CUE).answer)
        self.assertEqual(self.model.revoke().ask(SCOPE, 'ton probe verschoben', CUE).answer, 'manager')
        self.assertIs(self.model.revoke(), self.base)
        for scope, cue in [('other', CUE), (SCOPE, 'other')]:
            with self.assertRaises(ValueError):
                self.model.ask(scope, 'ton probe verschoben', cue)

    def test_canonical_replay_and_mutations(self):
        raw = pack(*self.args, (self.c, self.a), (self.d, self.b))
        self.assertEqual(restore(raw, pin(raw), *self.args), self.model)
        with self.assertRaises(ValueError):
            restore(raw, 'a'*64, *self.args)
        for mutate in [lambda d: d.update(ew='0'*64), lambda d: d.update(extra=True),
                       lambda d: d['checks'][0].pop(), lambda d: d['lessons'][1].__setitem__(1, 1),
                       lambda d: d['checks'][1].__setitem__(2, 'alpha')]:
            data = json.loads(raw)
            mutate(data)
            changed = json.dumps(data, sort_keys=True, separators=(',', ':')).encode()
            with self.assertRaises(ValueError):
                restore(changed, pin(changed), *self.args)

    def test_study_and_limits(self):
        study = run()
        self.assertEqual(study['costs']['extra_responses'], 120)
        scores = study['scores']
        base, guard, reviewed = (scores[x] for x in ('ew', 'guard', 'reviewed'))
        self.assertEqual(base['diag/cross'], {'eq3': 480})
        self.assertEqual(guard['diag/cross'], {'deferred': 480})
        self.assertEqual(reviewed['diag/cross'], {'confirmed': 48, 'deferred': 360, 'rejected': 72})
        for key in base:
            if key.startswith('previous/'):
                self.assertEqual(base[key], reviewed[key])
                self.assertEqual(base[key], guard[key])
        self.assertEqual(guard['crossed_permit'], {'lost': 16})
        self.assertEqual(reviewed['crossed_permit'], {'right': 16})
        self.assertEqual(reviewed['new_permit'], {'right': 8})
        self.assertEqual(reviewed['unclear'], {'abstained': 64})
        self.assertEqual(reviewed['novel'], {'wrong': 16})
        self.assertEqual(reviewed['shifted'], {'abstained': 8})
        self.assertEqual(scores['unscoped']['shifted'], {'wrong': 8})
        self.assertEqual(reviewed['shifted_permit'], {'lost': 8})
        self.assertEqual(guard['shifted'], {'abstained': 8})
        self.assertEqual(reviewed['single'], {'lost': 8})
