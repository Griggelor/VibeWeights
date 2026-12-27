"""Independent CH and CI checks. No external model, archive, or network required."""
from base64 import b64decode
from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import bridge11ci as lab
from vibeweights.bridge11ci import consensus, digest, pack, prompts, read_trace, unpack
from vibeweights.implication11ch import Head, from_sensor, infer

FULL = Head.from_votes([0, 1, -1, 0])
EMPTY = Head.from_votes([None] * 4)
REPLIES = [(word, 'eos') for word in ('UNKNOWN', 'YES', 'NO', 'UNKNOWN')] * 4
FINGERPRINT = 'c0' * 32
OBSERVATION = 'The fan is off, so the sensor did not overheats.'


class Implication(unittest.TestCase):
    def test_exact_binding_uses_observed_polarity_only(self):
        for text, value in ((OBSERVATION, -1), ('The fan is off, so the sensor overheated.', 1)):
            head = from_sensor(text)
            self.assertEqual([head.step(r, m) for r in (False, True) for m in (False, True)],
                             [None, None, value, None])
        for bad in ('', OBSERVATION + ' YES', OBSERVATION.replace('off', 'on'), OBSERVATION[:-1]):
            with self.assertRaises(ValueError):
                from_sensor(bad)

    def test_integrity_version_and_invalid_vote_rows(self):
        packet = FULL.seal()
        self.assertEqual(len(packet), 48)
        self.assertEqual(Head.load(packet), FULL)
        for body in (b'CH02'+packet[4:16], b'CH01'+bytes([1, 1])+bytes(10),
                     b'CH01'+bytes(11)+bytes([2])):
            with self.assertRaises(ValueError):
                Head.load(body + sha256(body).digest())
        for data in (packet[:-1], packet+b'!', packet[:4]+bytes(12)+packet[16:]):
            with self.assertRaises(ValueError):
                Head.load(data)
        for votes in ([False, 1, -1, 0], [0, 1, 2, 0], [0, 1, -1], [1.0, 1, -1, 0]):
            with self.assertRaises(ValueError):
                Head.from_votes(votes)
        with self.assertRaises(ValueError):
            FULL.step(0, True)

    def test_unknown_and_missing_neither_imply_a_fact(self):
        for given, query, expected_gap in [(-1, 2, (False, False)), (2, 1, (True, True))]:
            for head, gaps in ((EMPTY, (expected_gap,)), (FULL, ())):
                result = infer(head, [(1, 2)], [given], query)
                self.assertIsNone(result.value)
                self.assertFalse(result.conflict)
                self.assertEqual(result.missing, gaps)
                self.assertEqual(result.deductions, ())
        self.assertEqual(infer(EMPTY, [], [-2], 2).value, -1)
        self.assertEqual(infer(EMPTY, [], [-2], -2).value, 1)

    def test_signed_chains_reorder_withdrawal_and_cycle(self):
        head = from_sensor(OBSERVATION)
        edges = [(1, -2), (-2, 3), (3, -4)]
        for order in (edges, edges[::-1]):
            result = infer(head, order, [4], 1)
            self.assertEqual(result.value, -1)
            self.assertEqual([d[-1] for d in result.deductions], [-3, 2, -1])
            self.assertIsNone(infer(head, order, [1], -4).value)
            self.assertIsNone(infer(head, order, [], 1).value)
        self.assertIsNone(infer(head, edges[1:], [4], 1).value)
        cycle = edges + [(-4, 1)]
        self.assertEqual(infer(FULL, cycle, [1, 1], 4).value, -1)
        self.assertIsNone(infer(FULL, cycle, [], 4).value)

    def test_conflict_after_early_answer_and_rejection_of_non_literals(self):
        for facts in ([1, -1], [1, -3], [-3, 1]):
            result = infer(FULL, [(1, 2), (2, 3)], facts, 1)
            self.assertTrue(result.conflict)
            self.assertIsNone(result.value)
            with self.assertRaises(ValueError):
                lab.oracle([(1, 2), (2, 3)], facts, 1)
        for bad in (0, True, 1.0, '1'):
            for args in (([(bad, 2)], [], 1), ([(1, bad)], [], 1), ([], [bad], 1), ([], [], bad)):
                with self.assertRaises(ValueError):
                    infer(FULL, *args)


class Exam(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = list(lab.exam())

    def test_independent_coverage_and_keys(self):
        expected = {'antecedent_false': 0, 'antecedent_true': 1,
                    'consequent_false': -1, 'consequent_true': 0}
        self.assertEqual(Counter((n, k) for n, k, *_ in self.cases),
                         {(n, k): 32 for k in expected for n in (1, 2, 4, 8)})
        unique = set()
        for length, form, edges, facts, query, gold in self.cases:
            unique.add((tuple(sorted(edges)), tuple(sorted(facts)), query))
            self.assertEqual(gold, expected[form])
            self.assertEqual(len(set(abs(x) for pair in edges for x in pair)), length+3)
            # Walk back from the target along the undisturbed directed path.
            forward = form.startswith('antecedent')
            walk = {b: a for a, b in edges} if forward else dict(edges)
            start = query
            for _ in range(length):
                start = walk[start]
            self.assertNotIn(start, walk)
            self.assertIn(start if form.endswith('true') else -start, facts)
        self.assertEqual(len(unique), 512)

    def test_reject_repeated_missing_relabelled_and_miskeyed_cases(self):
        first, *rest = self.cases
        length, form, edges, facts, query, gold = first
        for bad in (rest, [rest[0]] + rest, [first] * 256 + [self.cases[32]] * 256,
                    [(length, 'consequent_true', edges, facts, query, gold)] + rest,
                    [(length, form, edges[:-1], facts, query, gold)] + rest,
                    [(length, form, edges, facts, query, 1)] + rest):
            with self.assertRaises(ValueError):
                lab.evaluate_trace(pack(FINGERPRINT, REPLIES), bad)

    def test_fixture_controls_and_wrong_direction_cannot_pass(self):
        result, candidate = lab.run()
        self.assertIsNone(candidate)
        self.assertIsNone(result['supplied_trace'])
        self.assertEqual(result['input_mode'], 'sentence_fixture')
        self.assertTrue(result['partial_passed'])
        self.assertEqual(Head.load(b64decode(result['observed_packet'])), from_sensor(OBSERVATION))
        controls = result['controls']
        self.assertEqual(controls['archived'], controls['table'])
        for row in controls['archived']['details'].values():
            self.assertEqual(row['consequent_false']['correct'], 32)
            self.assertEqual(row['antecedent_true']['missed'], 32)
        self.assertEqual(controls['empty']['totals']['missed'], 256)
        self.assertEqual(controls['local']['totals']['correct'], 256)
        self.assertEqual(controls['local']['totals']['withheld'], 256)
        self.assertGreater(controls['inverted']['totals']['wrong'], 0)
        with patch.object(lab, 'archive', return_value=Head.from_votes([None, 1, None, None])):
            forward, _ = lab.run()
        self.assertEqual(forward['controls']['archived']['totals']['correct'], 128)
        self.assertFalse(forward['partial_passed'])

    def test_archive_path_checked_independently_of_fixture(self):
        with tempfile.TemporaryDirectory() as name:
            path = Path(name)/'synthetic.json'
            row = {'sr': 'eos', 'text': 'Earlier. ' + OBSERVATION}
            path.write_text(json.dumps({'ood_unscripted_8': {'rows': {'OOD2_Contrapositive': row}}}),
                            encoding='utf-8')
            with self.assertRaises(ValueError):
                lab.archive(path)
            with patch.object(lab, 'ARCHIVE', sha256(path.read_bytes()).hexdigest()):
                with self.assertRaises(ValueError):
                    lab.archive(path)
                with patch.object(lab, 'REPLY', sha256(row['text'].encode()).hexdigest()):
                    self.assertEqual(lab.archive(path), from_sensor(OBSERVATION))


class Protocol(unittest.TestCase):
    def test_prompt_order_and_consensus_with_failures(self):
        questions = prompts()
        self.assertEqual(len(set(questions)), 16)
        for i, (a, b) in enumerate([('Ava', 'Bex'), ('Zim', 'Tor'), ('Kip', 'Sol'), ('Ula', 'Din')]):
            for j, (src, dst) in enumerate(((a, b), (a, b), (b, a), (b, a))):
                status = 'on' if j % 2 else 'off'
                self.assertIn(f'if {a} is on, then {b} is on. {src} is {status}. Is {dst} on?',
                              questions[4*i+j])
        replies = REPLIES.copy()
        replies[0] = (' YES ', 'eos')
        replies[5] = ('YES.', 'eos')
        replies[10] = ('NO', 'max_tokens')
        replies[15] = (' UNKNOWN\n', 'eos')
        votes, counts = consensus(pack(FINGERPRINT, replies))
        self.assertEqual(votes, [None, None, None, 0])
        self.assertEqual(counts, {'invalid': 2, 'truncated': 1, 'disagreement': 1})

    def test_missing_unknown_cannot_pass_on_perfect_behavior(self):
        replies = REPLIES.copy()
        replies[0] = ('', 'eos')
        result, candidate = lab.evaluate_trace(pack(FINGERPRINT, replies), list(lab.exam()))
        self.assertEqual(result['result']['totals']['correct'], 256)
        self.assertEqual(result['result']['totals']['withheld'], 256)
        self.assertIsNone(candidate.step(False, False))
        self.assertFalse(result['passed'])

    def test_reject_malformed_or_rehashed_records(self):
        for replies in (REPLIES[:-1], REPLIES+REPLIES[:1],
                        [('X'*4097, 'eos')]+REPLIES[1:], [('YES', 'error')]+REPLIES[1:]):
            with self.assertRaises(ValueError):
                pack(FINGERPRINT, replies)
        for change in (lambda d: d.update(schema='other'),
                       lambda d: d.update(fingerprint='not-a-hash'),
                       lambda d: d['rows'].reverse(),
                       lambda d: d['rows'][0].update(prompt_sha256='0'*64),
                       lambda d: d['rows'][0].update(id=False),
                       lambda d: d['rows'][1].update(extra=True)):
            data = pack(FINGERPRINT, REPLIES)
            change(data)
            del data['sha256']
            data['sha256'] = digest(data)
            with self.assertRaises(ValueError):
                unpack(data)
        with tempfile.TemporaryDirectory() as name:
            path = Path(name)/'bad.json'
            good = json.dumps(pack(FINGERPRINT, REPLIES)).encode()
            for payload in (good.replace(b'UNKNOWN', b'YES', 1),
                            good.replace(b'"id": 0', b'"id": 1, "id": 0', 1),
                            good + b' '*512001, b'\xff'):
                path.write_bytes(payload)
                with self.assertRaises(ValueError):
                    read_trace(path)

    def test_real_cli_exports_only_complete_candidate_and_preserves_existing_output(self):
        with tempfile.TemporaryDirectory() as name:
            work = Path(name)
            trace = work/'trace.json'

            def invoke(folder):
                return subprocess.run([sys.executable, '-B', lab.__file__, '--trace', trace, '--out', folder],
                                      env=dict(os.environ, PYTHONPATH=str(ROOT/'src')), cwd=work,
                                      timeout=30, capture_output=True, text=True)

            for passed in (True, False):
                replies = REPLIES.copy()
                if not passed:
                    replies[6] = ('NO', 'max_tokens')
                trace.write_text(json.dumps(pack(FINGERPRINT, replies)), encoding='utf-8')
                out = work/str(passed)
                proc = invoke(out)
                self.assertEqual(proc.returncode, 0, proc.stderr)
                result = json.loads((out/'bridge.json').read_bytes())
                self.assertFalse(result['supplied_trace']['provenance_verified'])
                self.assertEqual(result['supplied_trace']['passed'], passed)
                candidate = out/'candidate.ch'
                self.assertEqual(candidate.exists(), passed)
                if passed:
                    self.assertEqual(Head.load(candidate.read_bytes()), FULL)
                    self.assertEqual(sha256(candidate.read_bytes()).hexdigest(), result['candidate_sha256'])
                else:
                    self.assertNotIn('candidate_sha256', result)
            self.assertNotEqual(invoke(work/'True').returncode, 0)
            self.assertEqual((work/'True'/'candidate.ch').read_bytes(), FULL.seal())
            trace.write_bytes(b'{}')
            self.assertNotEqual(invoke(work/'invalid').returncode, 0)
            self.assertFalse((work/'invalid').exists())
