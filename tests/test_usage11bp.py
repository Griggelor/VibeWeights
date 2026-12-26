import json
import unittest

from language11bp import run
from transfer11bo import successor, Trial, Adviser, ROOT, panel
from usage11bp import play, stream, ARMS
from vibeweights.strategy11bo import History
from vibeweights.usage11bp import select, words


class Usage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        graphs, rule, model = successor()
        graph = graphs['100']
        cls.trial = Trial(graph, rule, json.loads((ROOT/'tests/transfer11bo.json').read_bytes()))
        cls.a = Adviser(graph, rule, model)
        cls.h, cls.board = panel('clean', 92600, cls.trial)

    def test_selection_reacts_to_current_window(self):
        for frequency in [True, False]:
            for key, expected in [('frfer', 'eniron'), ('fraigle', 'eneagle')]:
                window = [key] * 32
                self.assertEqual(select(self.a, self.h, window, set(), frequency=frequency),
                                 ((expected, 1),))
                self.assertEqual(select(self.a, self.h, window, {expected}, frequency=frequency), ())
        for cap in [True, False]:
            self.assertEqual(select(self.a, History(0, 0, 0, 0), ['frfer']*32, set(), cap=cap), ())
        for bad in [['frfer']*31, ['eniron']*32]:
            with self.assertRaises(ValueError):
                select(self.a, self.h, bad, set())

    def test_no_future_or_retroactive_credit(self):
        clock = []
        purchases = []

        class Board(dict):
            def __getitem__(self, k):
                purchases.append((len(clock), k))
                return super().__getitem__(k)

        def queries():
            for i in range(576):
                if i == 32:
                    self.assertEqual(purchases, [(32, 'eneagle')])
                clock.append(i)
                yield 'fraigle'

        stats, costs = play(self.trial, self.a, queries(), self.h, Board(self.board), 'prospective')
        self.assertEqual(costs, [33, 0, 0, 0, 0, 0])
        self.assertEqual((stats['gained'], stats['missed'], stats['calls']), (544, 32, 1))
        self.assertEqual(stats['audit_calls'], 48)

    def test_read_before_teaching_and_harm(self):
        board = dict(self.board, eneagle=('deFalke', 'deFalke'))
        stats, costs = play(self.trial, self.a, ['itaquila'] * 576, self.h, board, 'prospective')
        self.assertEqual(stats['gap_to_wrong'], 544)
        self.assertEqual(stats['lost'], 0)
        self.assertEqual(sum(costs), 32 + 1 + 544 * 5)

    def test_budget_and_source_drift(self):
        for mode in ('independent', 'plausible', 'shared', 'switch'):
            history, board = panel(mode, 92602, self.trial)
            for arm in ARMS:
                counts, costs = play(self.trial, self.a, stream(self.trial.keys, 92602, False),
                                     history, board, arm)
                self.assertLessEqual(counts['calls'], 12)
                self.assertEqual(sum(costs), 5*counts['wrong']+counts['missed']+counts['calls'])
                self.assertLessEqual(counts['unused'], counts['never_accepted'])
                self.assertEqual(counts['audit_calls'], 0 if arm in ('local', 'frequency') else 48)

    def test_isolated_retraction_and_free_input(self):
        report = run()
        self.assertEqual(report['keys_checked'], 325)
        for stage, eagle in [('before', 'deAdler'), ('after', None)]:
            found = {word: row for sentence in report[stage] for word, row in sentence}
            self.assertEqual(found['aigle']['candidate'], eagle)
            self.assertEqual(found['aquila']['candidate'], eagle)
            self.assertEqual(found['fer']['candidate'], 'deEisen')
            self.assertEqual(found['xylophonor']['action'], 'unknown')
        with self.assertRaises(ValueError):
            words(self.a, self.trial.book, 'en', 'eagle')

    def test_limit_no_contextual_disambiguation(self):
        book = self.trial.book.fresh()
        book.teach('eneagle', 'A', 'deAdler', 0)
        bird = dict(words(self.a, book, 'it', "Un'aquila vola."))
        city = dict(words(self.a, book, 'it', "Abito a L'Aquila."))
        self.assertEqual(city['aquila']['candidate'], 'deAdler')
        self.assertEqual(city['aquila'], bird['aquila'])
