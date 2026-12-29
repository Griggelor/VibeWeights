"""Challenges at the only two GE inputs and at withdrawal after local learning."""
from dataclasses import replace
import json
from unittest import TestCase

from scripts import transfer11ge as lab

from vibeweights import transfer11ge as ge
from vibeweights.assess11fa import pin


LOCAL = (('betrieb', -9), ('diagnose', 0), ('einsatz', 7), ('wartung', 1))
WORDS = ('wartung', 'betrieb')


class ReceiverGuard(TestCase):
    def setUp(self):
        self.base = ge.Receiver('owner', LOCAL)

    def test_signed_sum_must_be_reachable_by_eight_questions(self):
        totals = {0}
        for _ in range(8):
            totals = {old + reward for old in totals for reward in (-3, -1, 0, 1, 3)}
        for weight in range(-24, 26):
            data = bytes((0, weight+24))
            receipt = self.base.approve('receive', 'A', WORDS[:1], data.hex())
            with self.subTest(weight=weight):
                if weight in totals:
                    item, = self.base.receive('A', WORDS[:1], data, receipt).entries
                    self.assertEqual(item, ('A', 'wartung', weight, 0))
                else:
                    with self.assertRaises(ValueError):
                        self.base.receive('A', WORDS[:1], data, receipt)

    def test_same_ballot_cannot_support_both_opposites_or_split_allies(self):
        # Both arrived before the first block, hence the ballots are shared.
        for weight, votes in ((-8, 1), (8, 0), (8, 2)):
            with self.subTest(weight=weight, votes=votes), self.assertRaises(ValueError):
                replace(self.base, entries=(('A', 'wartung', 2, 1),
                                            ('B', 'wartung', weight, votes)),
                        stage=1, history='1'*64)

    def test_receipt_commits_owner_source_snapshot_and_delivery(self):
        packet = ge.wire({'wartung': 4, 'betrieb': -3}, WORDS)
        receipt = self.base.approve('receive', 'A', WORDS, packet.hex())
        with self.assertRaises(ValueError):
            self.base.receive('B', WORDS, packet, receipt)
        with self.assertRaises(ValueError):
            replace(self.base, owner='other').receive('A', WORDS, packet, receipt)
        with self.assertRaises(ValueError):
            self.base.receive('A', WORDS, packet[:-1]+bytes([27]), receipt)
        current = self.base.receive('A', WORDS, packet, receipt)
        stale = self.base.approve('receive', 'B', WORDS, packet.hex())
        with self.assertRaises(ValueError):
            current.receive('B', WORDS, packet, stale)

    def test_zero_effect_does_not_authorize_reuse_or_restore_retired_sources(self):
        def receive(base, source, value):
            data = ge.wire({'wartung': value, 'betrieb': -value}, WORDS)
            return base.receive(source, WORDS, data, base.approve('receive', source, WORDS, data.hex()))

        def feedback(first):
            words = ('wartung heute', 'betrieb heute', 'diagnose morgen', 'einsatz morgen')*2
            return tuple((w, 'geprueft', first if i == 0 else 0) for i, w in enumerate(words))

        both = receive(receive(self.base, 'A', 8), 'B', -8)
        reverse = receive(receive(self.base, 'B', -8), 'A', 8)
        self.assertEqual(reverse.pack(), both.pack())
        self.assertEqual(both.head(), self.base.head())
        local = LOCAL[:-1] + (('wartung', 5),)
        first = feedback(1)
        stale = self.base.approve('advance', local, first)
        with self.assertRaises(ValueError):
            both.advance(local, first, stale)
        approval = both.approve('advance', local, first)
        with self.assertRaises(ValueError):
            both.advance(local, feedback(3), approval)
        state = both.advance(local, first, approval)
        self.assertEqual(state.retired, (('A', 'wartung'),))
        self.assertEqual(dict(json.loads(state.head())[1]), dict(local, wartung=-999995))
        with self.assertRaises(ValueError):
            state.advance(local, first, approval)
        second = feedback(3)
        data = state.pack()
        restored = ge.Receiver.restore(data, pin(data))
        evolved = restored.advance(LOCAL, second, restored.approve('advance', LOCAL, second))
        with self.assertRaises(ValueError):
            ge.Receiver.restore(data, pin(evolved.pack()))
        self.assertEqual(dict(json.loads(evolved.head())[1]), dict(LOCAL, wartung=-499999))
        self.assertEqual(evolved.retired, (('A', 'wartung'),))
        self.assertEqual(evolved.local, LOCAL)
        # Withdraw only one of two cancelling nonzero values on another activity.
        survivor = evolved.withdraw('B', 'betrieb')
        self.assertEqual(dict(json.loads(survivor.head())[1]),
                         dict(LOCAL, wartung=-499999, betrieb=-500009))
        self.assertEqual(survivor.withdraw('A', 'betrieb').withdraw('B', 'wartung').head(),
                         self.base.head())
        with self.assertRaises(ValueError):
            receive(survivor, 'A', 8)


class ApplicationGuard(TestCase):
    def test_equal_hit_counts_on_disjoint_paid_statements_are_not_zero_changes(self):
        # The two actions cover distinct groups of 1 or 3 uses per scene.
        # Derive positions directly from simulator facts, without FT text or scoring.
        seed = 14003
        host = lab.ft.restore(lab.ft.snapshot(True))
        plans = [['geprueft']*16 for _ in lab.ARMS]
        plans[-1] = ['freigegeben']*16
        _, possible, hits, gained, dropped = lab.evaluate(host, seed, plans, 'table')
        expected = [set(), set()]
        for i, (_, _, _, frequent, truth) in enumerate(lab.scenes(seed, 'exam')):
            first = range(5*i, 5*i + (3 if frequent == 0 else 1))
            second = range(first.stop, 5*i+4)
            for k, slots in enumerate((first, second)):
                if truth[k]:
                    expected[k].update(slots)
        self.assertEqual(list(map(len, expected)), [25, 25])

        def positions(mask):
            self.assertEqual(len(mask), 20)
            return {i for i in range(80) if int(mask, 16) & (1 << i)}

        self.assertEqual(positions(possible), expected[0] | expected[1])
        self.assertEqual(positions(hits[-1]), expected[1])
        self.assertEqual(positions(gained), expected[1])
        self.assertEqual(positions(dropped), expected[0])
