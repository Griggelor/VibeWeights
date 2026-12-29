"""Integration with the real EX registry. No donor or large training run."""
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from scripts import review11fc as study
from vibeweights.assess11fa import Head, pin

lab = study.lab


def constant(k):
    return Head(tuple((x,)+(0.,)*11 for x in (k, 1., 1.)), (1, 1, 1))


class ReviewTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.registry = lab.registry(self.root)
        s = lab.teach(self.registry)
        self.raw, self.other = (lab.receipt(s, i) for i in range(2))
        self.review = study.complaint(s.branch.base, self.raw, constant(-1.))
        self.gate = self.review.gate(self.registry)
        v = self.gate.read()
        for row in (self.raw, self.other):
            v = self.gate.admit(v, row, s.generations)
        self.view = v

    def test_isolated_hold_does_not_remove_routing_anchor(self):
        original = self.view.portfolio
        bound = self.review.bind(self.registry, self.view)
        fresh = lab.registry(self.root)
        self.assertEqual(study.answers(self.review, fresh), [None, 'manager', 'assistant', None])
        self.assertEqual(fresh.read(), original)
        for text in ('rad', 'ofen', 'ton rad', 'ton '+lab.PATTERNS[0], 'unknown'):
            args = (lab.eq.SCOPE, text, lab.eq.CUE)
            self.assertEqual(self.review.ask(fresh, *args), original.branch.ask(*args))
        released = self.gate.detach(bound)
        self.assertEqual(study.answers(self.review, fresh)[0], 'manager')
        kept = replace(self.review, head=constant(1.))
        kept.bind(fresh, released)
        self.assertEqual(study.answers(kept, fresh)[0], 'manager')
        self.assertEqual(self.gate.read().status, 'rejected')

    def test_explicit_withdrawal_changes_conflict_and_only_one_member(self):
        bound = self.review.bind(self.registry, self.view)
        self.assertIsNone(study.answers(self.review, self.registry)[3])
        after = self.gate.withdraw(bound)
        self.assertEqual(after.portfolio.members, (pin(self.other),))
        self.assertEqual(study.answers(self.review, self.registry), [None, 'manager', 'assistant', 'manager'])
        with self.assertRaises(ValueError):
            self.review.bind(self.registry, after)

    def test_payload_bound_to_member_features_weights_and_tip(self):
        review = self.review
        bound = review.bind(self.registry, self.view)
        s = bound.portfolio
        with self.assertRaises(ValueError):
            self.gate.bind(bound, pin(self.other), bound.payload)
        with self.assertRaises(ValueError):
            self.gate.bind(bound, review.member, bound.payload.replace(b'hold', b'keep'))
        variants = [replace(review, head=constant(-.8)),
                    replace(review, case=replace(review.case, age=4))]
        for new in variants:
            self.assertNotEqual(new.payload(s), bound.payload)
            self.assertEqual(new.gate(self.registry).read().status, 'rejected')
            self.assertEqual(study.answers(new, self.registry)[0], 'manager')
        self.registry.withdraw(s.revision, pin(self.other))
        self.assertEqual(self.gate.read().status, 'stale')
        self.assertEqual(study.answers(review, self.registry)[0], 'manager')
        with self.assertRaises(ValueError):
            self.gate.bind(self.gate.read(), review.member, bound.payload)

    def test_no_assessment_of_foreign_witness_or_parent(self):
        review = self.review
        for changes in (dict(world='bakery', owner='mentor'), dict(owner='epsilon'),
                        dict(other='beta'), dict(cue='unknown')):
            with self.assertRaises(ValueError):
                replace(review, case=replace(review.case, **changes)).bind(self.registry, self.view)
        with self.assertRaises(ValueError):
            replace(review, raw=self.other).bind(self.registry, self.view)
        self.assertEqual(self.view, self.gate.read())

    def test_subprocess_checks_frozen_head_and_reconstructs_payload(self):
        head = self.review.head
        file = self.root/'head'
        file.write_bytes(head.pack())
        directory = self.root/'separate'
        directory.mkdir()
        result = study.trial(directory, head, True, file, pin(head.pack()))
        self.assertEqual(result['reviewed'], [None, 'assistant', 'manager', None])
        self.assertEqual(result['charges'], 2)

    def test_complaint_lineage_is_not_teacher_identity(self):
        for who in ('alias', 'alpha', 'unknown'):
            related = replace(self.review, complainant='alpha', inspector=who)
            with self.assertRaises(ValueError):
                related.bind(self.registry, self.view)
        related = replace(self.review, complainant='alpha', inspector='alias',
                          case=replace(self.review.case, same_origin=True))
        related.bind(self.registry, self.view)
        args = (self.registry, lab.eq.SCOPE, 'ton', lab.eq.CUE)
        result, status = related.observe(*args)
        self.assertEqual((result.answer, status), (None, 'verified'))
        result, status = self.review.observe(*args)
        self.assertEqual((result.answer, status), ('manager', 'rejected'))
