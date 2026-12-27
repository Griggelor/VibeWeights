"""Independent fixed-width accounting and teacher conflict checks for PT11EG."""
from unittest import TestCase
from unittest.mock import Mock, call

from vibeweights.budget11eg import teach
from vibeweights.inquiry11ef3 import Review
from vibeweights.mutual11ef2 import Links


def offer(n=24):
    terms = tuple('term' + c for c in 'abcdefghijklmnop')
    cues = tuple('cue' + c for c in 'abcdefghijklmnopqrtuvwxy'[:n])
    pairs = tuple((i, i) for i in range(16))
    return Review(Links(terms, cues, pairs), (1, 0, *range(2, 16)))


def votes(*answers):
    return Mock(side_effect=answers), Mock(side_effect=answers)


class BudgetTest(TestCase):
    def test_fixed_width_costs(self):
        for mode, limit, budget, count, bits, prompt in (
            ('binary', 'bits', 15, 15, 15, 135),
            ('free', 'bits', 15, 3, 15, 12),
            ('binary', 'calls', 8, 8, 8, 72),
            ('free', 'calls', 8, 8, 40, 32),
            ('free', 'bits', 4, 0, 0, 0),
            ('correct', 'bits', 0, 0, 0, 0),
            ('binary', 'bits', 99, 16, 16, 144),
        ):
            with self.subTest(mode=mode, limit=limit, budget=budget):
                teachers = votes(*([True if mode == 'binary' else None] * count))
                result = teach(offer(), teachers, budget, mode=mode, limit=limit)
                self.assertEqual((result.questions, result.answer_bits, result.prompt_bits),
                                 (count, bits, prompt))
                self.assertEqual([t.call_count for t in teachers], [count, count])
                self.assertEqual(result.disputed, 0)
                self.assertEqual(len(result.unit.pairs), count if mode == 'binary' else 0)

    def test_reserved_no_match_needs_fifth_bit_for_sixteen_cues(self):
        result = teach(offer(16), votes(None, 'cuep'), 10, mode='free')
        self.assertEqual((result.questions, result.answer_bits, result.prompt_bits), (2, 10, 8))
        self.assertEqual(result.unit.pairs, ((15, 0),))

    def test_correction_locks_cue_before_next_offer(self):
        for limit, budget in (('calls', 3), ('bits', 7)):
            teachers = votes(False, 'cuea', True)
            result = teach(offer(), teachers, budget, mode='correct', limit=limit)
            for teacher in teachers:
                self.assertEqual(teacher.call_args_list, [
                    call('termb', 'cueb'), call('termb', None), call('termc', 'cuec')])
            self.assertEqual((result.questions, result.answer_bits, result.prompt_bits), (3, 7, 22))
            self.assertEqual((result.accepted, result.corrected, result.disputed), (1, 1, 0))
            self.assertEqual(result.unit.pairs, ((0, 1), (2, 2)))

    def test_too_little_for_followup_still_allows_binary(self):
        teachers = votes(False, True, True, True, True)
        result = teach(offer(), teachers, 5, mode='correct')
        self.assertEqual((result.questions, result.answer_bits, result.prompt_bits), (5, 5, 45))
        self.assertEqual(result.unit.pairs, ((0, 0), (2, 2), (3, 3), (4, 4)))

    def test_dispute_charged_but_never_confirmed_or_requeried(self):
        teachers = Mock(side_effect=[False, False, None]), Mock(side_effect=[True, False, 'cuex'])
        result = teach(offer(), teachers, 7, mode='correct')
        self.assertEqual(result.unit.pairs, ())
        self.assertEqual((result.accepted, result.corrected, result.disputed), (0, 0, 2))
        self.assertEqual((result.questions, result.answer_bits, result.prompt_bits), (3, 7, 22))
        for teacher in teachers:
            self.assertEqual(teacher.call_args_list, [
                call('termb', 'cueb'), call('terma', 'cuea'), call('terma', None)])

    def test_exact_followup_budget_allows_correction_or_abstention(self):
        for reply, pairs in ((None, ()), ("cuex", ((22, 1),))):
            result = teach(offer(), votes(False, reply), 6, mode="correct")
            self.assertEqual((result.questions, result.answer_bits, result.prompt_bits), (2, 6, 13))
            self.assertEqual(result.unit.pairs, pairs)
            self.assertEqual((result.disputed, result.corrected), (0, len(pairs)))

    def test_rejected_pair_cannot_be_its_own_correction(self):
        with self.assertRaises(ValueError):
            teach(offer(), votes(False, 'cueb'), 6, mode='correct')

    def test_incompatible_answers(self):
        for answers, mode in (((True, False, 'cueb'), 'correct'), (('cuex', 'cuex'), 'free'),
                              ((1,), 'binary'), ((None,), 'binary'), (('missing',), 'free')):
            with self.subTest(answers=answers), self.assertRaises(ValueError):
                teach(offer(), votes(*answers), 10, mode=mode)

    def test_invalid_inputs_before_teacher_access(self):
        plan = offer()
        teachers = votes()
        for budget in (-1, True, 1.5):
            with self.assertRaises(ValueError):
                teach(plan, teachers, budget)
        with self.assertRaises(ValueError):
            teach(plan.answer(plan.next_pair(), True), teachers, 1)
        with self.assertRaises(ValueError):
            teach(plan, (teachers[0], teachers[0]), 1)
        for teacher in teachers:
            teacher.assert_not_called()
