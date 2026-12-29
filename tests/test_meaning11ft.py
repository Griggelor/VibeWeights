"""Cross-statement, host-revision and delayed-payoff probes on real FH copies."""
from dataclasses import replace
import unittest

from scripts import meaning11ft as lab
from vibeweights import meaning11ft as ft


class Meaning(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.host = lab.bind(lab.restore(lab.snapshot(False)), 11001)
        cls.ticket, _ = lab.purchase(cls.host, 'ofen', 'motor', 'geprueft', (True, False))

    def test_conflicting_focus_is_not_a_valid_ticket(self):
        focus, receipt = self.ticket
        for field in ('edge', 'revision', 'cue', 'scope'):
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.host.apply('ofen motor geprueft', (replace(focus, **{field: 'other'}), receipt))

    def test_actual_scope_and_raw_must_agree(self):
        text = 'ofen motor geprueft'
        with self.assertRaises(ValueError):
            lab.bind(self.host, 11002).apply(text, self.ticket)
        focus, (raw, digest) = self.ticket
        with self.assertRaisesRegex(ValueError, 'pin'):
            self.host.apply(text, (focus, (raw + b' ', digest)))
        other, _ = lab.purchase(self.host, 'ofen', 'motor', 'freigegeben', (True, True))
        with self.assertRaisesRegex(ValueError, 'different context'):
            self.host.apply(text, (focus, other[1]))

    def test_metamorphic_language_and_boundary(self):
        for text in ('motor geprueft ofen', 'ofen motor begutachtet', 'untersucht motor ofen'):
            self.assertEqual(self.host.apply(text, self.ticket), ('assistant', 'clarified'))
        self.assertIsNone(self.host.apply('untersucht motor ofen', self.ticket, False)[0])
        for text in ('ofen motor genehmigt', 'motor geprueft ton', 'ofen sensor geprueft',
                     'ofen motor erledigt', 'ofen zugelassen begutachtet'):
            self.assertIsNone(self.host.apply(text, self.ticket)[0])
        for text in ('ofen probe verlegt', 'ofen motor nicht geprueft', 'ofen motor motor'):
            with self.assertRaises(ValueError):
                self.host.apply(text, self.ticket)

    def test_no_license_from_agreement_alone(self):
        focus, _ = self.ticket
        for form, votes in [('residual', (True, True)), ('relation', (True, False)),
                            ('relation', (None, True)), ('relation', (False, False))]:
            raw = ft.fm.record(focus, form, votes, self.host.origins)
            out = self.host.apply('ofen motor untersucht', (focus, (raw, lab.pin(raw))))
            self.assertEqual(out, (None, 'unconfirmed'))

    def test_reward_swap_and_generalization(self):
        for action in ft.ACTIONS:
            weights, _ = ft.fit([('wartung heute', action, 3)])
            self.assertEqual(ft.choose(weights, 'morgen wartung'), action)
        with self.assertRaises(ValueError):
            ft.fit([('wartung heute', 'geprueft', True)])

    def test_delayed_trial_and_costs(self):
        report, _, expected = lab.trial(self.host, 11002, 0)
        self.assertEqual(len(expected), 16)
        self.assertFalse(set(lab.TRAIN) & set(lab.EXAM))
        scores = report['totals']
        for arm, result in scores.items():
            self.assertEqual(result['contacts'], 32)
            self.assertEqual(result['ambiguous'], 16)
            self.assertEqual(sum(result[k] for k in ('right', 'wrong', 'lost', 'silent')), 80)
            if arm != 'both_wrong':
                self.assertEqual(result['wrong'], 0)
        self.assertEqual(scores['learned']['training'], 64)
        self.assertGreater(scores['learned']['right'], scores['literal']['right'])
        self.assertEqual(scores['withdrawn']['right'], 0)
        self.assertGreater(scores['both_wrong']['wrong'], 0)
