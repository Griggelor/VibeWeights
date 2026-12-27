from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from scripts import utility11ep as lab
from vibeweights.credit11ep import Credit


class Experiment(unittest.TestCase):
    def test_independent_assessment_and_causal_order(self):
        with TemporaryDirectory() as root:
            home = Path(root)
            stream = lab.stream

            def learn(seed, turn, regime, channel):
                self.assertEqual(channel, 5)
                return stream(seed, turn, regime, channel)

            with patch.object(lab, 'stream', side_effect=learn):
                a = lab.train_one(home, 'stable', 1, 'credit')
                b = lab.train_one(home, 'shift', 1, 'credit')
                c = lab.train_one(home, 'stable', 1, 'need')
                d = lab.train_one(home, 'stable', 1, 'unreviewed')
            self.assertEqual(a['models'][0], b['models'][0])
            self.assertNotEqual(a['models'][1:], b['models'][1:])
            self.assertEqual(c['models'], d['models'])
            self.assertNotIn('observed', d['reviews'])
            self.assertGreater(a['reviews']['replacement'], 0)
            row = lab.evaluate_one(home, a, 'stable', 1, None, 'credit')
            self.assertEqual(row['right']+row['absent'], 320)
            self.assertEqual(row['wrong']+row['unexpected'], 0)
            self.assertEqual(row['old'], 40)
            with self.assertRaises(ValueError):
                lab.evaluate_one(home, dict(a, models=c['models']), 'stable', 1, None, 'credit')
            with self.assertRaises(ValueError):
                lab.evaluate_one(home, a, 'stable', 1, None, 'need')
            record = dict(a, models=c['models'])
            del record['binding']
            record['binding'] = lab.pin(lab.encode(['stable', 1, 'credit', record]))
            with self.assertRaisesRegex(ArithmeticError, 'choices'):
                lab.evaluate_one(home, record, 'stable', 1, None, 'credit')

    def test_real_wrong_teacher_answer_gets_negative_credit(self):
        board = lab.initial()
        correct = lab.labels(1, 0)
        flipped = {key: next(x for x in lab.TERMS if x != v) for key, v in correct.items()}
        book = Credit(lab.SCOPE)
        with patch.object(lab, 'labels', return_value=flipped):
            after, issued = lab.teach_epoch(board, book, 'credit', 1, 0)
        reviews = list(lab.follow(board, after, issued, 1, 0, 'stable'))
        self.assertTrue(any(x.wrong for x in reviews))
        self.assertTrue(all(not x.right for x in reviews))
        for x in reviews:
            book.review(x)
        self.assertAlmostEqual(sum(v for v, _ in book.estimates(1).values()),
                               -4*sum(x.wrong for x in reviews))

    def test_incomplete_arms_and_diagnostic_seed_are_rejected(self):
        scenario, policies, _ = lab.design(False, True)
        with TemporaryDirectory() as root:
            home = Path(root)
            records = {g: {p: [] for p in policies} for g in scenario}
            for data in (records, {'shift': records['shift']}, dict(records, flat={})):
                (home/'trained.json').write_bytes(lab.encode(data))
                with self.assertRaises(ValueError):
                    lab.records(home, False, False)
            self.assertFalse(set(lab.design(False, False)[2]) & set(lab.design(True, False)[2]))
