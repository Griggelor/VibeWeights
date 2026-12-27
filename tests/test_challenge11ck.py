"""CK against a different, hand-built finite machine and independent observations."""
from hashlib import sha256
import unittest
from unittest.mock import patch

import numpy as np

from vibeweights import challenge11ck as ck, core11cg as cg
from vibeweights.implication11ch import Head

HEAD = Head.from_votes([None, None, -1, None])
# Neither transition is the CG example. From 2, AA, AB, BA, BB end at 2, 3, 0, 1.
MOVES = ((0, 1, 3, 2), (1, 2, 0, 3))
ORDER = np.random.default_rng(411).permutation(32)
POSITIONS = np.array([0]*7 + [2]*25)
SWITCHES = np.arange(32) % 2


def model(switches=SWITCHES, constant=False):
    a, b, w, d = (np.zeros(shape) for shape in cg.SOURCE)
    if not constant:
        # Eight detectors for the pairs (state, input), packed in original CB order.
        for op, row in enumerate(MOVES):
            for state, target in enumerate(row):
                j = 4*op + state
                a[48+cg.POSITION[state], j] = a[52+cg.SWITCH[op], j] = 4
                b[j] = -6
                w[j, cg.POSITION[target]] = 1
    donor = (a, b, w, d)
    source = sha256(cg.weights(donor, cg.SOURCE)).hexdigest()
    kernel = cg.extract(donor, source)
    digest = sha256(kernel).hexdigest()
    facts = tuple(np.zeros(shape) for shape in cg.FACTS)
    facts[0][np.arange(64), np.r_[POSITIONS, switches]] = 1
    facts[0][:, 7] = np.arange(64)  # distinguish functionally equivalent reference rows
    facts[2][:4] = np.eye(4)
    return cg.assimilate(facts, kernel, source, digest), source, kernel, digest


def observe(switches, vehicles, routes):
    values = []
    for vehicle, route in zip(vehicles, routes, strict=True):
        state = POSITIONS[vehicle]
        for switch in route:
            state = MOVES[switches[switch]][state]
        values.append(state)
    return np.array(values)


class Challenges(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.params = model()
        cls.base, cls.source, cls.kernel, cls.digest = cls.params
        cls.facts, cls.core = cg.load(cls.base, cls.source)
        cls.probe = ck.search(POSITIONS, cls.core)
        cls.groups, cls.vehicles, cls.routes = ck.schedule(cls.probe, ORDER)
        cls.answers = observe(SWITCHES, cls.vehicles, cls.routes)

    def test_selects_second_available_position_and_honors_budget(self):
        self.assertIsNone(ck.search(POSITIONS, self.core, budget=1))
        self.assertEqual(self.probe, ck.Experiment(7, (0, 1), (2, 3, 0, 1), 2))
        self.assertEqual(ck.search(np.full(32, 2), self.core, budget=1).vehicle, 0)
        for budget in (True, 0, -1, 1.0):
            with self.assertRaises(ValueError):
                ck.search(POSITIONS, self.core, budget=budget)
        flat, source, _, _ = model(constant=True)
        self.assertIsNone(ck.propose(flat, source, ORDER, self.answers, HEAD))

    def test_independent_pairings_and_singletons(self):
        left, right = np.split(self.groups, 2)
        for matching in (left, right):
            self.assertEqual(sorted(matching.ravel()), list(range(32)))
        self.assertTrue({frozenset(p) for p in left}.isdisjoint(frozenset(p) for p in right))
        single = ck.search(POSITIONS, self.core, paired=False)
        groups, vehicles, routes = ck.schedule(single, ORDER)
        self.assertEqual(groups.shape, (32, 1))
        replies = observe(SWITCHES, vehicles, routes)
        np.testing.assert_array_equal(ck.decode(single, groups, [replies], HEAD)[0], SWITCHES)
        replies[5] = 3  # valid position but not a possible outcome for this probe
        self.assertTrue((ck.decode(single, groups, [replies], HEAD) == -1).all())

    def test_all_single_corruptions_rejected_but_one_round_can_be_fooled(self):
        damage = np.tile(self.answers, (96, 1))
        for i in range(96):
            damage[i, i//3] = (damage[i, i//3] + 1 + i % 3) % 4
        for head in (HEAD, None):
            rejected = ck.decode(self.probe, self.groups, damage, head)
            self.assertEqual(rejected.shape, (96, 32))
            self.assertTrue((rejected == -1).all())
            provisional = ck.decode(self.probe, self.groups[:16], damage[:48, :16], head)
            self.assertTrue((provisional >= 0).all())
            self.assertTrue((provisional != SWITCHES).any(axis=1).all())
            self.assertIsNone(ck.propose(self.base, self.source, ORDER, damage[-1], head))
            with self.assertRaises(ValueError):
                ck.propose(self.base, self.source, ORDER, self.answers[:16], head)
        for votes in ([None]*4, [None, None, 1, None], [None, None, -1, -1]):
            self.assertIsNone(ck.propose(self.base, self.source, ORDER, self.answers, Head.from_votes(votes)))

    def test_two_coordinated_fakes_are_indistinguishable(self):
        altered = SWITCHES.copy()
        altered[21] ^= 1
        forged = observe(altered, self.vehicles, self.routes)
        self.assertEqual(np.count_nonzero(self.answers != forged), 2)
        proposal = ck.propose(self.base, self.source, ORDER, forged, HEAD)
        self.assertEqual(proposal.updates, ((21, 0),))
        self.assertEqual(ck.propose(self.base, self.source, ORDER, self.answers, HEAD).updates, ())

    def test_invalid_positions_and_mixed_booleans_cannot_start_search(self):
        # If the empty-position guard regresses, stop before the unbounded search loop.
        for positions in ([], np.array([], dtype=int), [[1]], [-1], [4], [1, False], [np.bool_(True), 2]):
            with patch.object(ck.np, 'unique', side_effect=AssertionError('entered search')):
                with self.assertRaises(ValueError):
                    ck.search(positions, self.core)
        for paired in (0, 1, 'yes', None):
            with self.assertRaises(ValueError):
                ck.search(POSITIONS, self.core, paired=paired)
        with self.assertRaises(ValueError):
            ck.schedule(self.probe, [0, True, *range(2, 32)])
        for flag in (True, np.bool_(True)):
            replies = self.answers.tolist()
            replies[replies.index(1)] = flag
            with self.assertRaises(ValueError):
                ck.propose(self.base, self.source, ORDER, replies, HEAD)
            groups = self.groups.tolist()
            for row in groups:
                if 1 in row:
                    row[row.index(1)] = flag
            with self.assertRaises(ValueError):
                ck.decode(self.probe, groups, [self.answers], HEAD)

    def test_invalid_inputs_and_coverage(self):
        for order in (ORDER[:-1], np.zeros(32, int), ORDER.reshape(16, 2), ORDER.astype(float)):
            with self.assertRaises(ValueError):
                ck.schedule(self.probe, order)
        bad = self.groups.copy()
        bad[[0, 17]] = bad[[17, 0]]
        for groups in (self.groups[:-1], self.groups.ravel(), bad, self.groups.astype(float)):
            with self.assertRaises(ValueError):
                ck.decode(self.probe, groups, [self.answers], HEAD)
        for answers in ([], self.answers, [self.answers[:-1]], [self.answers.astype(float)],
                        [self.answers.astype(bool)], [[-1]*32], [[4]*32], [[256]*32]):
            with self.assertRaises(ValueError):
                ck.decode(self.probe, self.groups, answers, HEAD)

    def test_all_flips_reference_original_rows_only_and_selective_withdrawal(self):
        forged = observe(1-SWITCHES, self.vehicles, self.routes)
        revision = ck.propose(self.base, self.source, ORDER, forged, HEAD)
        self.assertEqual(len(revision.updates), 32)
        new = ck.rebuild(*self.params, revision)
        facts, core = cg.load(new, self.source)
        np.testing.assert_array_equal(cg.recall(facts)[1], 1-SWITCHES)
        for i in range(32):
            np.testing.assert_array_equal(facts[0][32+i], self.facts[0][32+(1-i%2)])
        np.testing.assert_array_equal(facts[0][:32], self.facts[0][:32])
        for a, b in zip((*facts[1:], *core), (*self.facts[1:], *self.core), strict=True):
            self.assertEqual(a.tobytes(), b.tobytes())
        self.assertEqual(ck.rebuild(*self.params, revision, tuple(range(32))), self.base)
        target = SWITCHES.copy()
        target[[0, 9]] ^= 1
        smaller = ck.propose(self.base, self.source, ORDER, observe(target, self.vehicles, self.routes), HEAD)
        keep = ck.rebuild(*self.params, revision, tuple(i for i in range(32) if i not in (0, 9)))
        self.assertEqual(keep, ck.rebuild(*self.params, smaller))
        with self.assertRaises(ValueError):
            ck.rebuild(new, self.source, self.kernel, self.digest, smaller)
        self.assertEqual(self.base, model()[0])

    def test_reject_invalid_updates_wrong_kernel_and_missing_peers(self):
        base_hash = sha256(self.base).hexdigest()
        valid = ck.Revision(base_hash, ((0, 1),))
        for bad in (((0, 0),), ((0, 1), (0, 1)), ((0, True),), ((0, 2),), ((32, 0),), ((False, 1),)):
            with self.assertRaises(ValueError):
                ck.rebuild(*self.params, ck.Revision(base_hash, bad))
        for withdraw in ((0, 0), (False,), (1,)):
            with self.assertRaises(ValueError):
                ck.rebuild(*self.params, valid, withdraw)
        with self.assertRaises(ValueError):
            ck.rebuild(self.base, self.source, self.kernel, '0'*64, valid)
        alternate = bytearray(self.kernel[:-32])
        alternate[36] ^= 1
        changed = bytes(alternate) + sha256(alternate).digest()
        with self.assertRaises(ValueError):
            ck.rebuild(self.base, self.source, changed, sha256(changed).hexdigest(), valid)
        lone = model(np.zeros(32, int))
        with self.assertRaises(ValueError):
            ck.rebuild(*lone, ck.Revision(sha256(lone[0]).hexdigest(), ((0, 1),)))
