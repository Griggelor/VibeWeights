"""Conformance and falsification tests for the active wiring experiment."""
from base64 import b64decode
from hashlib import sha256
from itertools import permutations, product
import json
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import core11cg as lab
from vibeweights import align11cl as cl
from vibeweights import core11cg as cg

# Physical CB operations converted by hand to the alphabet of the saved CG model.
CG_STEPS = ((0, 2), (3, 3), (2, 1), (1, 0))


def oracle(table, positions, commands):
    def answer(start, ops):
        physical = positions[start]
        for op in ops:
            physical = table[physical][commands[op]]
        return positions.index(physical)
    return answer


def synthetic_kernel(table, source):
    """Eight threshold units, one per (state, command), with arbitrary outputs."""
    a, b, w, d = (np.zeros(shape) for shape in cg.CORE)
    for i, (state, cmd) in enumerate(product(range(4), range(2))):
        a[state, i] = a[4+cmd, i] = 4
        b[i] = -6
        w[i, table[state][cmd]] = 1
        d[table[state][cmd]] += 1
    return cg._seal(cg.KERNEL, source, cg.weights((a, b, w, d), cg.CORE))


class AlignmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = lab.reference()[32800]
        cls.kernel = b64decode(json.loads(lab.EVIDENCE.read_bytes())['kernel32800'], validate=True)
        cls.core = cl.read_kernel(cls.kernel, cls.source, lab.EXAMPLE)
        cls.predictions = cl.prepare(cl.conjugates(cl.observe_steps(cls.core)))

    def test_all_wirings_from_manual_operations_and_actual_export(self):
        questions = {(s, ops) for n in range(2, 5) for s in range(4)
                     for ops in product((0, 1), repeat=n)}
        self.assertEqual(len(cl.QUERIES), 112)
        self.assertEqual(set(cl.QUERIES), questions)
        self.assertEqual(set(cl.MAPS), set(product(permutations(range(4)), permutations(range(2)))))
        source_a, source_b, source_w, source_d = self.core
        states, ops = np.repeat(np.arange(4), 2), np.tile([0, 1], 4)
        for pos, cmd in product(permutations(range(4)), permutations(range(2))):
            answer = oracle(CG_STEPS, pos, cmd)
            asked = []

            def endpoint(start, commands):
                self.assertIn((start, commands), questions)
                self.assertNotIn((start, commands), asked)
                asked.append((start, commands))
                return answer(start, commands)

            fit = cl.calibrate(self.predictions, endpoint)
            self.assertEqual(len(asked), 3)
            self.assertEqual(cl.MAPS[fit.choice], (pos, cmd))
            aligned = cl.transplant(self.kernel, self.source, lab.EXAMPLE, fit.log)
            expected = (np.stack([source_a[i] for i in pos] + [source_a[4+j] for j in cmd]),
                        source_b, np.column_stack([source_w[:, i] for i in pos]),
                        np.array([source_d[i] for i in pos]))
            self.assertEqual(aligned[36:-32], cg.weights(expected, cg.CORE))
            core = cl.read_kernel(aligned, self.source, sha256(aligned).hexdigest())
            np.testing.assert_array_equal(cg.transition(core, states, ops),
                                          [answer(i, (j,)) for i, j in zip(states, ops)])

    def test_mixed_long_routes_after_standalone_reload(self):
        pos, cmd = (3, 0, 1, 2), (1, 0)
        answer = oracle(CG_STEPS, pos, cmd)
        protocol = cl.calibrate(self.predictions, answer).log
        aligned = cl.transplant(self.kernel, self.source, lab.EXAMPLE, protocol)
        facts = lab.learn_facts(519, *lab.private_world(519))
        model = cg.assimilate(facts, aligned, self.source, sha256(aligned).hexdigest())
        loaded, _ = cg.load(model, self.source)
        self.assertEqual(cg.weights(facts, cg.FACTS), cg.weights(loaded, cg.FACTS))
        starts, switches = cg.recall(facts)
        vehicles = np.arange(32)
        routes = np.random.default_rng(815).integers(32, size=(32, 71))
        expected = []
        for i, route in enumerate(routes):
            ops = switches[route].tolist()
            expected.append([answer(starts[i], ops[:n]) for n in range(1, len(route)+1)])
        result = lab.isolated(model, self.source, [(vehicles, routes)])
        self.assertEqual(result['outputs'][0][1], expected)
        original = cg.assimilate(facts, self.kernel, self.source, lab.EXAMPLE)
        self.assertFalse(np.array_equal(cg.predict(original, self.source, vehicles, routes), expected))

    def test_different_donor_requires_its_own_questions(self):
        table = ((1, 2), (3, 3), (2, 1), (1, 0))
        other = synthetic_kernel(table, self.source)
        stamp = sha256(other).hexdigest()
        core = cl.read_kernel(other, self.source, stamp)
        np.testing.assert_array_equal(cl.observe_steps(core), table)
        predictions = cl.prepare(cl.conjugates(cl.observe_steps(core)))
        pos, cmd = (1, 2, 0, 3), (1, 0)
        fit = cl.calibrate(predictions, oracle(table, pos, cmd))
        self.assertEqual(cl.MAPS[fit.choice], (pos, cmd))
        aligned = cl.transplant(other, self.source, stamp, fit.log)
        actual = cl.read_kernel(aligned, self.source, sha256(aligned).hexdigest())
        answer = oracle(table, pos, cmd)
        np.testing.assert_array_equal(cl.observe_steps(actual),
                                      [[answer(i, [j]) for j in range(2)] for i in range(4)])
        with self.assertRaises(ValueError):
            cl.transplant(other, self.source, lab.EXAMPLE, fit.log)
        with self.assertRaises(ValueError):
            cl.transplant(self.kernel, self.source, lab.EXAMPLE, fit.log)

    def test_symmetry_stops_queries_and_prevents_transfer(self):
        table = tuple((i, i) for i in range(4))
        packet = synthetic_kernel(table, self.source)
        predictions = cl.prepare(cl.conjugates(np.array(table)))
        fit = cl.calibrate(predictions, lambda *_: self.fail('uninformative query'))
        self.assertIsNone(fit.choice)
        self.assertEqual(len(fit.matches), 48)
        self.assertEqual(fit.log, ())
        with self.assertRaises(ValueError):
            cl.transplant(packet, self.source, sha256(packet).hexdigest(), fit.log)

    def test_reject_incomplete_reordered_forged_and_oversized_protocol(self):
        log = ((1, 2, 12), (2, 2, 4), (66, 1, 1))
        self.assertEqual(cl.transplant(self.kernel, self.source, lab.EXAMPLE, log), self.kernel)
        for altered in (log[:-1], log[::-1], log+log[:1], ((True, 2, 12), *log[1:]),
                        (*log[:2], (66, 1, True)), ((1, 2, 11), *log[1:]),
                        ((1, -1, 12), *log[1:]), ((1, 4, 12), *log[1:])):
            with self.assertRaises(ValueError):
                cl.transplant(self.kernel, self.source, lab.EXAMPLE, altered)
        for invalid in (False, 0, 113, 1.5):
            with self.assertRaises(ValueError):
                cl.calibrate(self.predictions, lambda *_: 0, budget=invalid)
        short = cl.calibrate(self.predictions, lambda *_: 2, budget=2)
        self.assertIsNone(short.choice)
        self.assertEqual(short.log, log[:2])

    def test_unique_transcript_can_hide_changed_transition(self):
        answer = oracle(CG_STEPS, (0, 1, 2, 3), (0, 1))
        altered = oracle(((0, 2), (3, 3), (2, 0), (1, 0)), (0, 1, 2, 3), (0, 1))
        fit = cl.calibrate(self.predictions, altered)
        self.assertEqual(fit, cl.calibrate(self.predictions, answer))
        self.assertIsNotNone(fit.choice)
        self.assertEqual(0, altered(2, (1,)))
        imported = cl.transplant(self.kernel, self.source, lab.EXAMPLE, fit.log)
        loaded = cl.read_kernel(imported, self.source, lab.EXAMPLE)
        self.assertEqual(1, cg.transition(loaded, np.array([2]), np.array([1]))[0])

    def test_local_table_ambiguity_by_direct_enumeration(self):
        import align11cl as experiment

        log = ((1, 2, 12), (2, 2, 4), (66, 1, 1))
        # The three questions are 0→01, 0→10 and 1→0010.
        fits = []
        for x in product(range(4), repeat=4):
            for y in product(range(4), repeat=4):
                if y[x[0]] == x[y[0]] == 2 and x[y[x[x[1]]]] == 1:
                    fits.append((x, y))
        reversible = [(x, y) for x, y in fits if len(set(x)) == len(set(y)) == 4]
        self.assertEqual((len(fits), len(reversible)), (744, 14))
        for expected, bank in zip((fits, reversible), experiment.local_prior(), strict=True):
            fixed = sum(len({pair[j][i] for pair in expected}) == 1
                        for i, j in product(range(4), range(2)))
            self.assertEqual(fixed, 0)
            self.assertEqual(experiment.possibilities(bank, log), [len(expected), fixed])
