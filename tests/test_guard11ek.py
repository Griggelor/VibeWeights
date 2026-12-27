"""Small public fixtures independent of the EK experiment and its topics."""
from dataclasses import replace
from random import Random
import unittest

from vibeweights.inquiry11ek import Inquiry


SEED = [('arzt rot', 'medizin'), ('arzt blau', 'medizin'),
        ('brot warm', 'essen'), ('brot kalt', 'essen')]
OFFERS = ('suppe topf', 'suppe teller', 'suppe tasse', 'wasser glas')


class DialogGuard(unittest.TestCase):
    def test_receipt_requires_same_session_and_valid_answer(self):
        session = Inquiry(SEED, OFFERS)
        other = Inquiry(SEED, OFFERS)
        q = session.next_question('direct')
        foreign = other.next_question('direct')
        before = session.router
        for wrong in (foreign, replace(q)):
            with self.assertRaises(ValueError):
                session.answer(wrong, 'essen')
        for wrong in (False, None, 'unlisted'):
            with self.assertRaises(ValueError):
                session.answer(q, wrong)
        with self.assertRaises(ValueError):
            session.next_question('active')
        self.assertEqual((session.router, session.log), (before, ()))
        session.answer(q, 'essen')
        with self.assertRaises(ValueError):
            session.answer(q, 'essen')
        self.assertEqual(len(session.log), 1)
        self.assertEqual(other.log, ())

    def test_exact_cost_for_four_scenes_and_four_response_codes(self):
        for policy in ('direct', 'random', 'uncertain'):
            session = Inquiry(SEED, OFFERS)
            rng = Random(41)
            # Two bits each for kind, scene ID and response.
            self.assertIsNone(session.next_question(policy, remaining=5, rng=rng))
            q = session.next_question(policy, remaining=6, rng=rng)
            session.answer(q, 'unknown')
            self.assertEqual((session.log[0].sent, session.log[0].received), (4, 2))

    def test_second_confirmation_then_conflict_on_unseen_phrase(self):
        session = Inquiry(SEED, OFFERS)
        for reply, result in [('essen', None), ('essen', 'essen'), ('medizin', None)]:
            session.answer(session.next_question('direct'), reply)
            self.assertEqual(session.router.route('suppe frisch')[0], result)
            self.assertEqual(session.router.route('arzt heute')[0], 'medizin')
        self.assertEqual(session.router.route('arzt brot')[1], 'conflict')
        self.assertIsNone(session.router.route('not arzt')[0])
