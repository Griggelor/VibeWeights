"""Small independent FA controls. No simulation calibration or external reader."""
from dataclasses import replace
from hashlib import sha256
from itertools import product
import json
from random import Random
import unittest
from unittest.mock import Mock, call

from vibeweights.assess11fa import Case, Head, apply, plan, receipt, retract
from vibeweights.experts11el import Council
from vibeweights.world11eh import Router, School


def pin(data):
    return sha256(data).hexdigest()


FIRST = Case('port', 'calm', 'alpha', 'beta', 0, 1, 'pending', 0, False, 0., 0.)
SECOND = replace(FIRST, world='school', uses=3, age=2, previous=-1, status='confirmed')


def fixed(keep, check, teach):
    return Head(tuple((float(value),)+(0.,)*11 for value in (keep, check, teach)), (1, 1, 1))


class AssessmentTests(unittest.TestCase):
    def test_exact_ridge_and_round_trip(self):
        # One observation per action. x=(1,0,1/2,0,...), w=y*x/(1+x.x).
        data = [(FIRST, 'check', 1), (FIRST, 'teach', 0), (FIRST, 'keep', -4)]
        head = Head.fit(data)
        self.assertEqual(head.samples, (1, 1, 1))
        for row, y in zip(head.weights, (-4, 1, 0), strict=True):
            self.assertEqual(row, (round(4*y/9, 9), 0., round(2*y/9, 9))+(0.,)*9)
        raw = head.pack()
        reopened = Head.unpack(raw, pin(raw))
        self.assertEqual(reopened, head)
        self.assertEqual(reopened.pack(), raw)
        self.assertEqual(plan(reopened, (FIRST,), 1), ('check',))
        self.assertEqual(plan(reopened, (FIRST,), 0), ('hold',))

    def test_untrusted_or_malformed_head(self):
        raw = fixed(-1, .5, 1).pack()
        with self.assertRaisesRegex(ValueError, 'unverified'):
            Head.unpack(raw, pin(raw+b' '))
        doc = json.loads(raw)
        for data in (raw+b' ', b'[]', b'{}', b'{"a":1,"a":2}',
                     json.dumps(doc | {'samples':[1, 0, 1]}, sort_keys=True, separators=(',', ':')).encode(),
                     json.dumps(doc | {'weights':[]}, sort_keys=True, separators=(',', ':')).encode()):
            with self.assertRaises(ValueError):
                Head.unpack(data, pin(data))

    def test_invalid_case_and_calibration(self):
        for fields in (dict(uses=True), dict(uses=0), dict(age=-1), dict(previous=False),
                       dict(same_origin=1), dict(owner='beta'), dict(other_value=float('nan'))):
            with self.assertRaises(ValueError):
                replace(FIRST, **fields)
        missing = [(FIRST, 'keep', 1), (FIRST, 'check', -4)]
        for extra in ([], [(FIRST, 'teach', True)], [(FIRST, 'teach', -1)],
                      [(replace(FIRST, status='withdrawn'), 'teach', 1)]):
            with self.assertRaises(ValueError):
                Head.fit(missing+extra)

    def test_exhaustive_budget_and_order(self):
        rng = Random(72)
        prices = {'keep':0, 'hold':0, 'check':1, 'teach':2}
        for _ in range(100):
            head = Head(tuple(tuple(rng.uniform(-2, 1) for _ in range(12))
                              for _ in range(3)), (1, 1, 1))
            cases = tuple(replace(FIRST, world=w, age=rng.randrange(7), uses=rng.randrange(1, 9),
                                  status=rng.choice(('pending', 'confirmed', 'missing', 'withdrawn')),
                                  previous=rng.randrange(-1, 2), same_origin=bool(rng.randrange(2)),
                                  original_value=rng.uniform(-4, 1), other_value=rng.uniform(-4, 1))
                          for w in ('a', 'b', 'c', 'd'))
            budget = rng.randrange(9)
            scores = [head.estimate(c) for c in cases]
            def score(path):
                return (sum(c.uses*s[a] for c,s,a in zip(cases, scores, path, strict=True)),
                        -sum(prices[a] for a in path))
            allowed = [('keep',) if c.status=='withdrawn' else tuple(prices) for c in cases]
            optimum = max(score(path) for path in product(*allowed) if sum(map(prices.get, path)) <= budget)
            got = plan(head, cases, budget)
            self.assertEqual(score(got), optimum)
            self.assertEqual(got, plan(head, cases[::-1], budget)[::-1])
            self.assertTrue(all(a in valid for a,valid in zip(got, allowed, strict=True)))

    def test_zero_budget_and_cheapest_tie(self):
        rows = (FIRST, SECOND, replace(FIRST, world='bus', status='withdrawn'))
        self.assertEqual(plan(fixed(-1, .5, 1), rows, 0), ('hold', 'hold', 'keep'))
        self.assertEqual(plan(fixed(1, 1, 1), rows, 6), ('keep',)*3)
        self.assertEqual(plan(fixed(-1, 1, 1), rows, 1), ('hold', 'check', 'keep'))
        self.assertEqual(plan(fixed(1, 0, 0), (), 0), ())
        for args in (((FIRST, FIRST), 3), (rows, False), (rows, -1)):
            with self.assertRaises(ValueError):
                plan(fixed(1, 0, 0), *args)


class InterventionTests(unittest.TestCase):
    def setUp(self):
        router = Router.fit((word+' '+tail, role) for word,role in [('pier','port'), ('desk','school')]
                            for tail in ('eins','zwei'))
        school = School('trial', router, ('doctor','pilot'), ('calm','old'), ('alpha','beta','local'),
                        (('port','local','old',1,'pilot'), ('school','local','old',1,'doctor'),
                         ('port','alpha','calm',1,'doctor'), ('school','alpha','calm',1,'pilot')))
        self.parent = Council.from_school(school)
        self.old = self.parent.pack()
        self.base = pin(self.old)
        self.cases = FIRST, SECOND

    def answers(self, model):
        model = Council.unpack(model.pack(), pin(model.pack()))
        def ask(text, cue):
            return model.ask('trial', text, cue, 'doctor', 'pilot').answer
        self.assertEqual((ask('pier', 'old'), ask('desk', 'old')), ('pilot', 'doctor'))
        return ask('pier', 'calm'), ask('desk', 'calm')

    def test_all_validation_before_first_cost(self):
        contact = Mock(return_value=True)
        for tail in (FIRST, replace(SECOND, owner='local'), replace(SECOND, other='local'),
                     replace(SECOND, other='ghost'), replace(SECOND, status='withdrawn'),
                     replace(SECOND, world='absent'), replace(SECOND, cue='old', owner='local')):
            with self.assertRaises(ValueError):
                apply(self.parent, self.base, (FIRST, tail), ('check','check'), 2, contact)
        for digest, actions, budget in [(self.base, ('check','teach'), 2),
                                        (self.base, ('check','bogus'), 3),
                                        (self.base, ('check',), 3),
                                        ('0'*64, ('check','teach'), 3)]:
            with self.assertRaises(ValueError):
                apply(self.parent, digest, self.cases, actions, budget, contact)
        ambiguous = self.parent.record('trial','school','beta','calm',1,'pilot')
        with self.assertRaises(ValueError):
            apply(ambiguous, pin(ambiguous.pack()), self.cases, ('check','teach'), 3, contact)
        contact.assert_not_called()

    def test_verdict_never_supplies_a_term_and_old_roles_survive(self):
        for verdict, target in [(True, 'doctor'), (False, None), (None, None)]:
            contact = Mock(return_value=verdict)
            model, replies = apply(self.parent, self.base, self.cases, ('check','hold'), 1, contact)
            contact.assert_called_once_with(FIRST, 'check')
            self.assertEqual(replies, (verdict, None))
            self.assertEqual(self.answers(model), (target, None))
        self.assertEqual(self.parent.pack(), self.old)

    def test_source_and_reply_type(self):
        shared = replace(FIRST, same_origin=True)
        for case, action, result in [(shared,'check',True), (FIRST,'check',1),
                                     (FIRST,'teach',True), (FIRST,'teach','alien')]:
            with self.assertRaises(ValueError):
                apply(self.parent, self.base, (case,), (action,), 2, lambda *args: result)
        for action, reply in [('check', False), ('teach', None)]:
            contact = Mock(return_value=reply)
            model, _ = apply(self.parent, self.base, (shared,), (action,), 2, contact)
            contact.assert_called_once_with(shared, action)
            self.assertEqual(self.answers(model), (None, 'pilot'))

    def test_free_intervention_and_callback_failure(self):
        blocked = Mock(side_effect=AssertionError('unexpected cost'))
        model, _ = apply(self.parent, self.base, self.cases, ('keep','hold'), 0, blocked)
        self.assertEqual(self.answers(model), ('doctor', None))
        blocked.assert_not_called()
        contact = Mock(side_effect=[False, RuntimeError('interrupted')])
        with self.assertRaisesRegex(RuntimeError, 'interrupted'):
            apply(self.parent, self.base, self.cases, ('check','teach'), 3, contact)
        self.assertEqual(contact.call_args_list, [call(FIRST,'check'), call(SECOND,'teach')])
        self.assertEqual(self.parent.pack(), self.old)

    def test_selective_withdrawal_and_retained_payment(self):
        actions = ('check', 'teach')
        contact = Mock(side_effect=[False, 'doctor'])
        child, replies = apply(self.parent, self.base, self.cases, actions, 3, contact)
        self.assertEqual(self.answers(child), (None, 'doctor'))
        self.assertEqual(child.school.history[-1], ('school', 'beta', 'calm', 1, 'doctor'))
        outcome = pin(child.pack())
        proof = receipt(self.base, self.cases, actions, replies, 3, outcome)
        for released, expected in [((), (None, 'doctor')), ((FIRST.key,), ('doctor','doctor')),
                                   ((SECOND.key,), (None, 'pilot')),
                                   ((FIRST.key, SECOND.key), ('doctor','pilot'))]:
            restored = retract(self.parent, self.cases, actions, replies, 3, outcome, proof, frozenset(released))
            self.assertEqual(self.answers(restored), expected)
            if len(released)==2:
                self.assertEqual(restored.pack(), self.old)
        self.assertEqual(contact.call_args_list, [call(FIRST,'check'), call(SECOND,'teach')])

    def test_foreign_or_inconsistent_receipt(self):
        actions = ('check','teach')
        child, replies = apply(self.parent, self.base, self.cases, actions, 3,
                               Mock(side_effect=[False, 'doctor']))
        digest = pin(child.pack())
        proof = receipt(self.base, self.cases, actions, replies, 3, digest)
        args = [self.parent, self.cases, actions, replies, 3, digest, proof, frozenset()]
        for index, value in enumerate([child, self.cases[::-1], ('hold','teach'), (None,'doctor'),
                                       4, self.base, '0'*64, frozenset({('port','old')})]):
            modified = args.copy()
            modified[index] = value
            with self.assertRaisesRegex(ValueError, 'wrong correction basis'):
                retract(*modified)
        bad = receipt(self.base, self.cases, actions, replies, 3, self.base)
        with self.assertRaisesRegex(ValueError, 'inconsistent earlier decision'):
            retract(self.parent, self.cases, actions, replies, 3, self.base, bad, frozenset())
