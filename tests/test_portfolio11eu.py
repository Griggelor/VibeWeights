"""Combine independently valid EQ3 receipts, including hostile interactions."""
from hashlib import sha256
from itertools import permutations
import json
import unittest

from vibeweights.demand11eo import Workshop
from vibeweights.discovery11eq import Experience
from vibeweights.portfolio11eu import assemble
from vibeweights.retention11eq3 import pack, restore
from vibeweights.world11eh import Router, School


def pins(receipts):
    return tuple(sha256(raw).hexdigest() for raw in receipts)


def example(text, term, source='check'):
    return Experience(text, 'spark', term, source)


class Portfolio(unittest.TestCase):
    def setUp(self):
        router = Router.fit([('hill sky', 'land'), ('hill high', 'land'),
                             ('sea wave', 'bay'), ('sea deep', 'bay')])
        w = Workshop.empty(School('quiz', router, ('artist', 'doctor'),
                                  ('spark',), ('a', 'b', 'check')))
        for world, term in (('land', 'artist'), ('bay', 'doctor')):
            w = w.revise(w.pin, 'quiz', world, 'a', 'spark', 1, term)
        self.base = w
        self.original = w.council.pack()

    def receipt(self, anchors, denial, *, term='doctor', train=(), checks=(), alias=None):
        rows = [example(anchors+' north', term, 'a'), example(anchors+' south', term, 'b'),
                example(denial, None, 'a'), *train]
        probes = [example(word+' grove', term) for word in anchors.split()]
        probes.extend([example('hill path', 'artist'), example('sea path', 'doctor'),
                       example('hill '+denial, None), *checks])
        links = ()
        if alias:
            links = ((2, len(rows)),)
            rows.append(example(alias, None, 'b'))
            probes.append(example('sea '+alias, None))
        raw = pack(self.base, rows, probes, links)
        self.assertEqual(restore(raw, pins((raw,))[0], self.base.pin).status, 'accepted')
        return raw

    def join(self, *receipts):
        return assemble(self.base, receipts, pins(receipts[::-1]))

    def assert_conflict(self, first, second):
        # Both members must work individually, including at the EU boundary.
        for raw in (first, second):
            self.assertEqual(len(self.join(raw).active.council.heads), 3)
        for pair in ((first, second), (second, first)):
            with self.assertRaises(ValueError):
                self.join(*pair)
        self.assertEqual(self.original, self.base.council.pack())

    def test_order_and_removal_preserve_other_experts_and_denials(self):
        members = (self.receipt('pine oak', 'red flag', alias='hold still'),
                   self.receipt('cedar', 'white mark', term='artist'),
                   self.receipt('elm', 'blue note'))
        combined = self.join(*members)
        self.assertEqual(len(combined.active.council.heads), 5)
        for order in permutations(members):
            branch = assemble(self.base, order, pins(members))
            self.assertEqual(branch.active.council.pack(), combined.active.council.pack())
            self.assertEqual(branch.denied, combined.denied)
            self.assertEqual(branch.rollback().council.pack(), self.original)
            for text, answer in [('hill high', 'artist'), ('sea wave', 'doctor'),
                                 ('pine green', 'doctor'), ('oak pine', 'doctor'),
                                 ('cedar green', 'artist'), ('elm green', 'doctor')]:
                self.assertEqual(branch.ask('quiz', text, 'spark').answer, answer)
            for text in ('oak cedar', 'pine hill', 'elm pine'):
                self.assertEqual(branch.ask('quiz', text, 'spark').reason, 'conflict')
            for text in ('flag hill red', 'still hold pine', 'mark white sea', 'note blue cedar'):
                self.assertEqual(branch.ask('quiz', text, 'spark').reason, 'withheld')
        for index in range(len(members)):
            branch = self.join(*members[:index], *members[index+1:])
            self.assertEqual(len(branch.active.council.heads), 4)
            for i, (word, answer, denied) in enumerate((
                    ('oak', 'doctor', 'flag red'), ('cedar', 'artist', 'mark white'),
                    ('elm', 'doctor', 'note blue'))):
                self.assertEqual(branch.ask('quiz', word, 'spark').answer,
                                 None if i == index else answer)
                self.assertEqual(branch.ask('quiz', 'hill '+denied, 'spark').answer,
                                 'artist' if i == index else None)
            self.assertEqual(branch.ask('quiz', 'sea still hold', 'spark').answer,
                             'doctor' if index == 0 else None)
        empty = self.join()
        self.assertEqual(empty.active.council.pack(), self.original)
        self.assertEqual(empty.denied, ())
        self.assertEqual(self.base.council.pack(), self.original)

    def test_shared_denial_lives_until_last_member_withdrawn(self):
        a = self.receipt('pine', 'red flag')
        b = self.receipt('cedar', 'flag red')
        for order in ((a, b), (a,), (b,)):
            branch = self.join(*order)
            self.assertEqual(branch.denied, (frozenset(('red', 'flag')),))
            self.assertEqual(branch.ask('quiz', 'sea red extra flag', 'spark').reason, 'withheld')
        self.assertEqual(self.join().ask('quiz', 'sea red extra flag', 'spark').answer, 'doctor')

    def test_authorized_membership_and_exact_parent(self):
        a = self.receipt('pine', 'red flag')
        b = self.receipt('cedar', 'blue note')
        other = self.receipt('elm', 'white mark')
        expected = pins((a, b))
        for receipts, requested in (
                ((a,), expected), ((a, b), expected[:1]), ((a, other), expected),
                ((a, a), pins((a, a))), ((a, b), pins((a, a))), ((a,), pins((a, a))),
                ((a, a), pins((a,))), ((a, b), (expected[0], None)),
                ((a, bytearray(b)), expected), ((a, b[:-1]), expected),
                ((), expected), ((a,), ())):
            with self.assertRaises(ValueError):
                assemble(self.base, receipts, requested)
        newer = self.base.revise(self.base.pin, 'quiz', 'land', 'a', 'spark', 2, 'artist')
        self.assertEqual(newer.council.heads, self.base.council.heads)
        with self.assertRaises(ValueError):
            assemble(newer, (a, b), expected)

    def test_even_rehashed_member_must_replay_its_probes(self):
        a = self.receipt('pine', 'red flag')
        b = self.receipt('cedar oak', 'blue note', alias='hold still')
        for index in (0, 1, -1):
            data = json.loads(b)
            data['checks'].pop(index)
            broken = json.dumps(data, sort_keys=True, separators=(',', ':')).encode()
            with self.assertRaises(ValueError):
                self.join(a, broken)

    def test_partial_anchor_overlap_with_same_or_opposite_meaning(self):
        a = self.receipt('oak pine', 'red flag')
        for term in ('artist', 'doctor'):
            self.assert_conflict(a, self.receipt('cedar oak', 'blue note', term=term))

    def test_new_anchor_can_break_an_older_answer_without_overlapping_anchors(self):
        b = self.receipt('cedar', 'blue note')
        for extra in (dict(checks=[example('hill cedar', 'artist')]),
                      dict(checks=[example('pine cedar', 'doctor')]),
                      dict(train=[example('pine cedar', 'doctor', 'a')])):
            self.assert_conflict(self.receipt('pine', 'red flag', **extra), b)

    def test_foreign_veto_against_training_and_probe(self):
        b = self.receipt('cedar', 'white mark', alias='hold still')
        for extra in (dict(checks=[example('hill still hold', 'artist')]),
                      dict(train=[example('still pine hold', 'doctor', 'b')]),
                      dict(checks=[example('pine hold still', 'doctor')])):
            self.assert_conflict(self.receipt('pine', 'red flag', **extra), b)

    def test_negative_probe_cannot_turn_into_a_positive_answer(self):
        a = self.receipt('pine', 'red flag', checks=[example('cedar extra', None)])
        b = self.receipt('cedar', 'white mark')
        self.assert_conflict(a, b)

    def test_unanswered_positive_probe_cannot_be_vetoed_or_answered_wrongly(self):
        b = self.receipt('cedar', 'white mark')
        for text, expected, reason in [('pine hill white mark', 'doctor', 'conflict'),
                                       ('cedar forest', 'artist', 'unknown')]:
            a = self.receipt('pine', 'red flag', checks=[example(text, expected)])
            self.assertEqual(self.join(a).ask('quiz', text, 'spark').reason, reason)
            self.assert_conflict(a, b)

    def test_empty_membership_cannot_authorize_a_detached_council(self):
        a = self.receipt('pine', 'red flag')
        branch = self.join(a)
        for parent in (branch.active, branch.active.council, None):
            with self.assertRaises(ValueError):
                assemble(parent, (), ())

    def test_five_members_are_not_limited_to_the_four_topic_panel(self):
        words = ('pine', 'oak', 'elm', 'cedar', 'birch')
        members = tuple(self.receipt(word, 'red flag') for word in words)
        branch = self.join(*members)
        self.assertEqual(len(branch.active.council.heads), 7)
        self.assertEqual(len(branch.active.council.school.history), 12)
        owners = set()
        for word in words:
            result = branch.ask('quiz', 'green '+word, 'spark')
            self.assertEqual(result.answer, 'doctor')
            owners.add(result.expert)
        self.assertEqual(len(owners), 5)
        self.assertNotIn(None, owners)
        self.assertEqual(branch.ask('quiz', 'sea red flag', 'spark').reason, 'withheld')

    def test_equal_empty_answers_do_not_hide_a_new_veto(self):
        text = 'white mark extra'
        a = self.receipt('pine', 'red flag', checks=[example(text, None)])
        b = self.receipt('cedar', 'white mark')
        self.assertEqual(self.join(a).ask('quiz', text, 'spark').reason, 'unknown')
        self.assertEqual(self.join(b).ask('quiz', text, 'spark').reason, 'withheld')
        self.assert_conflict(a, b)
