"""Family identity, removal, equivariance and independent end-to-end checks."""
import json
from pathlib import Path
import runpy
from unittest import TestCase

from scripts import crowd11iz as lab
from vibeweights import crowd11iz as iz

VERIFY = runpy.run_path(str(Path(__file__).resolve().parents[1] /
                            'docs/evidence/pt11/source11is/verify_iz.py'))
D = iz.Delivery
A, B, C = D('a', (4, 0), 'x'), D('b', (0, 3), 'x'), D('c', (4, 0))


class Family(TestCase):
    def test_exact_copy_does_not_change_the_average(self):
        expected = (((1000000, 1000000), 2),)
        self.assertEqual(iz.pool((A, B, C)), expected)
        self.assertEqual(iz.pool((C, A, B)), expected)
        self.assertEqual(iz.pool((B, A)), expected)
        self.assertEqual(iz.pool((C, A)), (((4, 0), 1),))
        self.assertEqual(iz.pool((A, B, C), families=False), (((0, 3), 1), ((4, 0), 1)))

    def test_unknowns_are_separate_and_opposites_cancel(self):
        self.assertEqual(iz.pool(()), ())
        self.assertEqual(len(iz.pool((C, D('d', (-4, 0))))), 2)
        self.assertEqual(iz.pool((A, D('d', (-4, 0), 'x'))), ())
        self.assertEqual(len(iz.pool((A, D('d', (1, 0), 'y')))), 2)

    def test_malformed_and_ambiguous_origins(self):
        for args in (('', (1,)), ('x', (True,)), ('x', (0,)), ('x', (1,), ' ')):
            with self.assertRaises(ValueError):
                D(*args)
        for deliveries in ((A, A), (A, D('a', (0, 1))), (A, D('b', (1,))),
                           (A, D('b', A.row, 'other')), [A], (None,)):
            with self.assertRaises(ValueError):
                iz.pool(deliveries)

    def test_vote_requires_positive_personal_evidence_for_a_family(self):
        model, _ = lab.frozen()
        for second, expected in ((1, 0), (-1, 1)):
            agent = lab.s.Receiver('w', (((1, 0), 1), ((0, 1), second)), lab.sources((A, B)))
            e = agent.evidence()
            self.assertEqual(iz.compile_row(e, model, (A, B))[1:], (1, expected))
            self.assertEqual(iz.compile_row(e, model, (A, B), guard=False)[1:], (1, 0))
            self.assertEqual(iz.compile_row(e, model, (A, B), families=False)[0], e.compile(model))

    def test_missing_contact_is_no_evidence(self):
        model, _ = lab.frozen()
        agent = lab.s.Receiver('w', (((1, 0), 1), ((0, 1), -1)), lab.sources((A, B)))
        t = agent.issue((1, 1))
        with self.assertRaises(ValueError):
            agent.evidence()
        agent.settle(t, None)
        self.assertEqual(iz.compile_row(agent.evidence(), model, (A, B))[2], 1)
        t = agent.issue((2, 1))
        agent.settle(t, t.chosen.answer == 0)
        self.assertEqual(iz.compile_row(agent.evidence(), model, (A, B))[2], 0)

    def test_after_removal_require_matching_deliveries(self):
        model, _ = lab.frozen()
        agent = lab.s.Receiver('w', (((1, 0), 1),), lab.sources((A, B)))
        state = agent.without('a').evidence()
        with self.assertRaises(ValueError):
            iz.compile_row(state, model, (A, B))
        with self.assertRaises(ValueError):
            iz.compile_row(state, model, (D('b', A.row),))
        self.assertEqual(iz.compile_row(state, model, (B,))[0], state.compile(model))


class Experiment(TestCase):
    def test_independent_rebuild_all_cells_and_isolated_process(self):
        report = lab.run([26520])
        self.assertEqual(len(report['groups']), 24)
        cal = VERIFY['calibration']()
        for budget, mode, (row,), digest in report['groups']:
            expected, answers, _ = VERIFY['exercise'](26520, mode, budget, cal)
            self.assertEqual(lab.wire(row), lab.wire(expected))
            self.assertEqual(digest, VERIFY['digest']([answers]))

    def test_copies_have_exact_pair_coefficients(self):
        model = lab.frozen()
        for seed in (26521, 26524, 26527):
            base = lab.trial(seed, 'pair', 2, *model)[3]
            repeated = lab.trial(seed, 'copies', 2, *model)[3]
            self.assertEqual(repeated, base)

    def test_shared_lineage_is_only_information_difference(self):
        _, data = lab.school(26520, lab.W[0])
        family = lab.deliveries(data, 'family')
        hidden = lab.deliveries(data, 'hidden')
        self.assertEqual(lab.sources(family), lab.sources(hidden))
        self.assertEqual(len(iz.pool(family)), 2)
        self.assertEqual(len(iz.pool(hidden)), 4)

    def test_verifier_rejects_mutated_first_mask(self):
        v = VERIFY
        d = json.loads((v['HERE']/'iz.json').read_bytes())
        row = d['groups'][0][2][0]
        self.assertEqual(row[0], 26648)
        for field in (2, 3, 4):
            previous = row[field]
            row[field] = None
            with self.assertRaisesRegex(ValueError, '26648 6 none'):
                v['verify'](d)
            row[field] = previous
