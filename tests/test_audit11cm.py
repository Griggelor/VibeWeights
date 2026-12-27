"""Independent endpoint simulation and coverage of the actual CM decision tree."""
from collections import Counter
from hashlib import sha256
from itertools import permutations, product
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import audit11cm as lab
from vibeweights import align11cl as cl
from vibeweights.audit11cm import Auditor, catalogue

STEPS = ((0, 2), (3, 3), (2, 1), (1, 0))
QUESTIONS = tuple((start, ops) for length in (2, 3, 4)
                  for start in range(4) for ops in product((0, 1), repeat=length))


def oracle(table):
    def ask(start, ops):
        for command in ops:
            start = table[start][command]
        return start
    return ask


class AuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source, cls.kernel, _ = lab.trial.inputs()
        cls.auditor = Auditor(cls.kernel, cls.source, lab.trial.lab.EXAMPLE)

    def test_budget_cutoffs_and_first_witness(self):
        full = self.auditor.evaluate(oracle(STEPS))
        self.assertEqual(full.status, 'isolated')
        self.assertEqual(full.kernel, self.kernel)
        self.assertEqual(full.transcript, ((1, 2), (2, 2), (66, 1), (68, 0), (3, 1)))
        for limit in range(1, 5):
            result = self.auditor.evaluate(oracle(STEPS), budget=limit)
            self.assertIsNone(result.kernel)
            self.assertEqual(result.status, 'no unique proposal' if limit < 3 else 'unresolved alternatives')
            self.assertEqual(result.transcript, full.transcript[:limit])
        for limit in (5, 8, 112):
            self.assertEqual(self.auditor.evaluate(oracle(STEPS), budget=limit), full)
        for limit in (False, 0, -1, 3.0, 113):
            with self.assertRaises(ValueError):
                self.auditor.evaluate(lambda *_: self.fail('queried despite bad budget'), budget=limit)

    def test_cl_would_admit_three_nearby_machines_cm_rejects_all(self):
        valid = cl.calibrate(self.auditor.predictions, oracle(STEPS))
        self.assertIsNotNone(valid.choice)
        for wrong in (0, 2, 3):
            alternative = (*STEPS[:2], (2, wrong), STEPS[3])
            ask = oracle(alternative)
            self.assertEqual(cl.calibrate(self.auditor.predictions, ask), valid)
            result = self.auditor.evaluate(ask)
            self.assertIsNone(result.kernel)
            self.assertEqual(result.status, 'counterexample')
            self.assertEqual(result.transcript[-1], (3, wrong))
            self.assertEqual(len(result.transcript), 5)

    def test_invalid_or_interrupted_answers_never_complete_an_assessment(self):
        for prefix in ([], [2, 2, 1], [2, 2, 1, 0]):
            for bad in (True, None, -1, 4, 1.0, np.int64(1)):
                values = iter([*prefix, bad])
                with self.assertRaises(ValueError):
                    self.auditor.evaluate(lambda *_: next(values))
            answers = iter(prefix)

            def interrupted(*args):
                value = next(answers, None)
                if value is None:
                    raise TimeoutError
                return value

            with self.assertRaises(TimeoutError):
                self.auditor.evaluate(interrupted)
        self.assertEqual(self.auditor.evaluate(oracle(STEPS)).kernel, self.kernel)

    def test_entire_catalogue_against_radix_arithmetic_and_no_cache_mutation(self):
        bank = catalogue()
        self.assertEqual(cl.QUERIES, QUESTIONS)
        self.assertEqual(bank.shape, (65536, 112))
        self.assertEqual(bank.dtype, np.uint8)
        with self.assertRaises(ValueError):
            bank.setflags(write=True)
        # Machine m's transition from s on c is base-four digit 2*s+c of m.
        ids = np.arange(65536, dtype=np.int32)
        powers = 4**np.arange(8, dtype=np.int32)
        for i, (start, ops) in enumerate(QUESTIONS):
            state = start
            for op in ops:
                state = ids // powers[2*state + op] % 4
            np.testing.assert_array_equal(bank[:, i], state)

    def test_real_tree_partitions_every_machine_once_and_matches_published_counts(self):
        # Record actual callback I/O, including early exits, through the full script.
        # Independently group by transcript instead of replaying its pending-id stack.
        leaves = {}
        original = Auditor.evaluate

        def record(auditor, query, budget=8):
            calls = []

            def observe(start, ops):
                value = query(start, ops)
                calls.append((QUESTIONS.index((start, ops)), value))
                return value

            result = original(auditor, observe, budget)
            self.assertEqual(tuple(calls), result.transcript)
            self.assertLessEqual(len(calls), 8)
            self.assertEqual(len(calls), len({i for i, _ in calls}))
            self.assertEqual(leaves.setdefault(tuple(calls), result), result)
            return result

        with patch.object(Auditor, 'evaluate', record):
            report = lab.run()
        saved = json.loads((ROOT/'docs/evidence/pt11/audit11cm/audit.json').read_bytes())
        self.assertEqual(json.loads(json.dumps(report)), saved)
        self.assertTrue(report['passed'])
        self.assertEqual(report['shifted'], {'counterexample': 1008, 'no unique proposal': 144})
        self.assertEqual({(tuple(r['states']), tuple(r['commands'])) for r in report['rows']},
                         set(product(permutations(range(4)), permutations(range(2)))))
        self.assertEqual(len(report['rows']), 48)
        self.assertEqual(len({r['sha256'] for r in report['rows']}), 48)
        # The catalogue is independently checked above. Mark all machines matching
        # each complete path, regardless of whether the experiment accepted it.
        answers = catalogue()
        visits = np.zeros(65536, dtype=int)
        rejected = Counter()
        admitted = set()
        for transcript, result in leaves.items():
            mask = np.ones(65536, dtype=bool)
            for i, answer in transcript:
                mask &= answers[:, i] == answer
            count = int(mask.sum())
            self.assertGreater(count, 0)
            visits[mask] += 1
            if result.kernel is None:
                rejected[result.status] += count
                continue
            self.assertEqual(result.status, 'isolated')
            self.assertEqual(count, 1)
            machine = int(np.flatnonzero(mask)[0])
            digest = sha256(result.kernel).hexdigest()
            core = cl.read_kernel(result.kernel, self.source, digest)
            self.assertEqual(cl.observe_steps(core).ravel().tolist(),
                             [(machine // 4**i) % 4 for i in range(8)])
            admitted.add(digest)
        self.assertTrue((visits == 1).all())
        self.assertEqual(admitted, {r['sha256'] for r in report['rows']})
        self.assertEqual(rejected, report['all_rejections'])
        self.assertEqual(sum(rejected.values()), 65488)
        self.assertEqual(sum(len(row['answers']) for row in report['rows']), 243)
        self.assertEqual(sum(len(QUESTIONS[i][1]) for row in report['rows']
                             for i, _ in row['answers']), 645)
