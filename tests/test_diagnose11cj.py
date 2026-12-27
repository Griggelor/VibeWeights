"""Independent checks for the closed-world diagnostic experiment and its blind spot."""
from hashlib import sha256
import json
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import diagnose11cj as cj
from vibeweights import core11cg as cg
from vibeweights.diagnose11cj import counterfactuals, diagnose, shadow
from vibeweights.implication11ch import Head


def physical_ends(positions, switches, batch, changes):
    """Simulate in physical coordinates. No calls to the donor, head or lab oracle."""
    vehicles, routes = batch
    active = switches.copy()
    active[list(changes)] ^= 1
    state = positions[vehicles]
    for ids in routes.T:
        state = np.array([[1, 2, 3, 0], [1, 0, 2, 3]])[active[ids], state]
    return np.array([1, 3, 0, 2])[state]


class DiagnosisTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source, cls.kernel, cls.head = cj.inputs()
        cls.evidence = json.loads((cj.lab.ROOT / 'docs/evidence/pt11/diagnose11cj/diagnose.json').read_bytes())
        cls.world = cj.lab.private_world(173000)
        facts = cj.lab.learn_facts(173000, *cls.world)
        cls.model = cg.assimilate(facts, cls.kernel, cls.source, cj.lab.EXAMPLE)

    def test_choice_budget_ties_and_no_reuse(self):
        # Column 1 partitions the six candidates 2/2/2, better than 5/1 or 3/3.
        bank = np.array([[0, 0, 0], [0, 1, 0], [0, 2, 0],
                         [0, 0, 1], [0, 1, 1], [1, 2, 1]])
        asked = []

        def observe(i):
            self.assertNotIn(i, asked)
            asked.append(i)
            return int(bank[4, i])

        one = diagnose(bank, observe, self.head, limit=1)
        self.assertEqual((one.status, one.remaining, one.probes),
                         ('ambiguous', (1, 4), ((1, 1, 2),)))
        asked.clear()
        result = diagnose(bank, observe, self.head)
        self.assertEqual(asked, [1, 2])
        self.assertEqual((result.survivor, result.status), (4, 'unique'))
        self.assertEqual(result, diagnose(bank, lambda i: int(bank[4, i]), None))
        tied = np.array([[1, 1], [0, 0]])
        self.assertEqual(diagnose(tied, lambda i: 1, self.head).probes, ((0, 1, 1),))
        for head in (Head.from_votes([None]*4), Head.from_votes([None, None, 1, None])):
            asked.clear()
            result = diagnose(bank, observe, head)
            self.assertEqual(sorted(asked), [0, 1, 2])
            self.assertEqual(result.remaining, tuple(range(6)))

    def test_contradiction_and_invalid_feedback(self):
        bank = np.array([[1, 1], [1, 2]])
        result = diagnose(bank, lambda i: 3, self.head)
        self.assertEqual((result.status, result.remaining, result.survivor), ('inconsistent', (), None))
        for answer in (-1, 4, True, 1.0, None):
            with self.assertRaises(ValueError):
                diagnose(bank, lambda i: answer, self.head)
        for limit in (False, 0, -2, 1.5):
            with self.assertRaises(ValueError):
                diagnose(bank, lambda i: 1, self.head, limit=limit)
        for malformed in (np.empty((1, 0), int), bank.ravel(), bank.astype(float), -bank, bank+2):
            with self.assertRaises(ValueError):
                diagnose(malformed, lambda i: 1, self.head)

    def test_all_shadow_rows_match_independent_physics(self):
        batch = np.repeat(np.arange(32), 32), np.tile(np.arange(32), 32)[:, None]
        bank = counterfactuals(self.model, self.source, *batch)
        before, original = cg.load(self.model, self.source)
        fingerprint = sha256(self.model).digest()
        for candidate in range(33):
            changed = (candidate-1,) if candidate else ()
            expected = physical_ends(*self.world, batch, changed)
            np.testing.assert_array_equal(bank[candidate], expected)
            model = shadow(self.model, self.source, self.kernel, cj.lab.EXAMPLE, candidate)
            np.testing.assert_array_equal(cg.predict(model, self.source, *batch)[:, 0], expected)
            facts, core = cg.load(model, self.source)
            rows = np.flatnonzero((before[0] != facts[0]).any(1)).tolist()
            self.assertEqual(rows, [31+candidate] if candidate else [])
            for a, b in zip((*before[1:], *original), (*facts[1:], *core), strict=True):
                self.assertEqual(a.tobytes(), b.tobytes())
        self.assertEqual(sha256(self.model).digest(), fingerprint)

    def test_shadow_refuses_bad_binding_or_unavailable_reference(self):
        for candidate in (False, -1, 33, 1.0):
            with self.assertRaises(ValueError):
                shadow(self.model, self.source, self.kernel, cj.lab.EXAMPLE, candidate)
        with self.assertRaises(ValueError):
            shadow(self.model, self.source, self.kernel, '0'*64, 1)
        facts = tuple(np.zeros(shape) for shape in cg.FACTS)
        uniform = cg.assimilate(facts, self.kernel, self.source, cj.lab.EXAMPLE)
        with self.assertRaisesRegex(ValueError, 'missing reference'):
            shadow(uniform, self.source, self.kernel, cj.lab.EXAMPLE, 1)

    def test_reproduce_double_fault_with_unobserved_second_switch(self):
        rng = np.random.default_rng(173000)
        search = cj.tasks(rng, 128, 13)
        confirm = cj.tasks(rng, 4, 17)
        exam = cj.tasks(rng, 128, 23)
        bank = counterfactuals(self.model, self.source, *search)
        truth = physical_ends(*self.world, search, (18, 19))
        raw = diagnose(bank, lambda i: int(truth[i]), self.head)
        self.assertEqual((raw.survivor, raw.probes), (20, ((100, 1, 6), (48, 0, 1))))
        self.assertNotIn(18, confirm[1])
        fixed = shadow(self.model, self.source, self.kernel, cj.lab.EXAMPLE, 20)
        np.testing.assert_array_equal(cg.predict(fixed, self.source, *confirm)[:, -1],
                                      physical_ends(*self.world, confirm, (18, 19)))
        target = physical_ends(*self.world, exam, (18, 19))
        before = cg.predict(self.model, self.source, *exam)[:, -1] == target
        after = cg.predict(fixed, self.source, *exam)[:, -1] == target
        self.assertEqual((before.sum(), after.sum(), (before & ~after).sum(), (~before & after).sum()),
                         (42, 54, 19, 31))
        live = cj.line(173000, self.source, self.kernel, self.head)
        saved = self.evidence['results']['173000']['rows'][0]
        self.assertEqual(json.loads(json.dumps(live)), saved)
        self.assertIn([42, 'double', 'archive', [18, 19], 20, [[100, 1, 6], [48, 0, 1]]],
                      saved['false_accepts'])
        conflict = live['groups']['conflicting']['archive']
        self.assertEqual((conflict['unique'], conflict['accepted'], conflict['lost']), (1, 0, 0))

    def test_partial_edits_and_failures_remain_visible(self):
        coverage = []
        for start in cj.SEEDS:
            series = self.evidence['results'][str(start)]
            report = cj.summary(series['rows'], start)
            self.assertEqual(report, series)
            self.assertFalse(report['criteria']['stress'])
            self.assertEqual(report['groups']['single']['archive']['right'], 320)
            self.assertEqual(report['groups']['single']['direct'], report['groups']['single']['archive'])
            with self.assertRaises(ValueError):
                cj.summary(series['rows'][:-1], start)
            for row in series['rows']:
                rng = np.random.default_rng(row['seed'])
                cj.tasks(rng, 128, 13)
                _, checks = cj.tasks(rng, 4, 17)
                for _, group, arm, pair, candidate, _ in row['false_accepts']:
                    if arm == 'archive':
                        self.assertEqual(group, 'double')
                        self.assertIn(candidate-1, pair)
                        missing, = set(pair) - {candidate-1}
                        coverage.append(int((checks == missing).sum()))
        self.assertEqual(sorted(coverage), [0]*11+[1]*12+[2]*4)

    def test_counterfactual_input_contract_matches_predict(self):
        expected = counterfactuals(self.model, self.source, np.array([1]), np.array([[1, 2]]))
        np.testing.assert_array_equal(counterfactuals(self.model, self.source, [1], [[1, 2]]), expected)
        for vehicles, routes in (([-1], [[0]]), ([0], [[32]]), ([1], [[False]]),
                                 ([0], [[]]), ([0, 1], [[1]])):
            for function in (cg.predict, counterfactuals):
                with self.assertRaises(ValueError):
                    function(self.model, self.source, vehicles, routes)

    def test_no_gain_on_an_already_perfect_baseline(self):
        rows = json.loads(json.dumps(self.evidence['results']['173000']['rows']))
        item = rows[0]['groups']['intact']['archive']
        self.assertEqual((item['before'], item['after']), (128, 128))
        item.update(lost=1, gained=1)
        with self.assertRaises(ValueError):
            cj.summary(rows, 173000)
