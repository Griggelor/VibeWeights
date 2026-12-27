from dataclasses import replace
from itertools import combinations
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from scripts import value11ev as ev
from vibeweights.credit11ep import Trial, Review
from vibeweights.demand11eo import Need
from vibeweights.value11ev import Offer, Returns, allocate

PIN = 'a'*64
A = Trial('lesson', 0, PIN, 'b'*64, 'campus', 'one')
B = Trial('lesson', 0, 'b'*64, 'c'*64, 'campus', 'two')


def offer(cue='one', price=2, channel='left'):
    return Offer(Need(PIN, 'campus', cue, 2), 'author', channel, price)


class TestReturns(unittest.TestCase):
    def setUp(self):
        self.r = Returns('lesson', ev.CHANNELS)
        self.r.register(A, 'author', 'left')

    def test_single_transition_per_question(self):
        with self.assertRaises(ValueError):
            self.r.register(replace(B, cue='one'), 'other', 'right')

    def test_entire_window_required(self):
        self.r.observe(0,[('campus','left')]*3)
        with self.assertRaises(ValueError):
            self.r.review(Review(A.key,1,1,999,0))


class TestAudit(unittest.TestCase):
    def test_recomputed_hash_is_not_proof_of_choice(self):
        with TemporaryDirectory() as d:
            root = Path(d)
            row = ev.play(root, 'stable', 'silent', 121)
            for mutation in (dict(policy='joint'), dict(pending=-1)):
                changed = dict(row, **mutation)
                del changed['binding']
                changed['binding'] = ev.ep.pin(ev.ep.encode(changed))
                with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                    ev.evaluate_one(root, 'stable', changed['policy'], 121, changed, None)

    def test_training_never_uses_exam_or_unpaid_answer(self):
        def traffic(seed, turn, group, stream):
            self.assertEqual(stream, 5)
            return iter(())
        with patch.object(ev, 'visits', traffic), patch.object(ev,'outcome',side_effect=AssertionError):
            row = ev.play(None, 'stable', 'silent', 121)
        self.assertTrue(all(not keys for pin, keys in row['turns']))

    def test_first_half_identical_across_shifts(self):
        reference = ev.play(None, 'stable', 'joint', 120)
        for group in ('role','both'):
            row = ev.play(None, group, 'joint', 120)
            self.assertEqual(row['turns'][:10], reference['turns'][:10])
        self.assertGreater(reference['reviews']['corrected'], 0)


class TestFeedback(unittest.TestCase):
    def setUp(self):
        self.r = Returns('lesson', ev.CHANNELS)
        self.r.register(A,'author','left')
        self.p = {'campus':1}

    def test_wrong_channel_and_duplicate_leave_state_intact(self):
        raw = self.r.pack()
        for channel in ('left','missing'):
            with self.assertRaises(ValueError):
                self.r.register(B,'author',channel)
            self.assertEqual(raw, self.r.pack())
        self.r.register(B,'author','right')

    def test_replacement_and_replay(self):
        self.r.observe(0,[('campus','left')]*12)
        before = self.r.estimate(self.p)
        self.assertGreater(before(offer()),before(offer(channel='right')))
        bad = Review(A.key,1,1,0,12)
        self.assertTrue(self.r.review(bad))
        self.assertFalse(self.r.review(bad))
        # One reviewed lesson, even if applied twelve times.
        self.assertAlmostEqual(self.r.estimate(self.p,split=False)(offer()), -.125)
        self.r.observe(1, [])
        raw = self.r.pack()
        for mark in (Review(A.key,2,2,11,0), Review(A.key,2,2,11,1),
                     Review(B.key,2,2,12,0), Review(A.key,1,2,12,0)):
            with self.assertRaises(ValueError):
                self.r.review(mark)
            self.assertEqual(raw,self.r.pack())
        self.r.review(Review(A.key,2,2,12,0))
        raw = self.r.pack()
        again = Returns.unpack(raw,ev.ep.pin(raw))
        self.assertAlmostEqual(again.estimate(self.p,split=False)(offer()), .5*(1-2.5/6))
        self.assertEqual(again.pack(), raw)
        with self.assertRaises(ValueError):
            Returns.unpack(raw+b' ',ev.ep.pin(raw))
        doc = json.loads(raw)
        doc['events'][-1][-1][-2] = 50
        changed = ev.ep.encode(doc)
        with self.assertRaises(ValueError):
            Returns.unpack(changed,ev.ep.pin(changed))

    def test_no_evidence_no_teacher_vote(self):
        with self.assertRaises(ValueError):
            self.r.review(Review(A.key,1,0,0,0))
        self.r.observe(0,[('campus','right')])
        before = self.r.estimate(self.p)(offer())
        self.r.review(Review(A.key,1,1,0,0))
        self.assertEqual(self.r.estimate(self.p)(offer()), before)
        for demand in ({}, {'campus':True}, {'campus':.5}, {'campus':float('nan')}):
            with self.assertRaises(ValueError):
                self.r.estimate(demand)

    def test_delayed_feedback_requires_observed_window(self):
        with self.assertRaises(ValueError):
            self.r.observe(0,[('campus','left'),('campus','unknown')])
        self.r.observe(0,[])
        with self.assertRaises(ValueError):
            self.r.observe(0,[])


class TestBudget(unittest.TestCase):
    def test_exact_against_all_subsets(self):
        offers = tuple(offer(c, price) for c,price in zip('abcdefg',(2,3,3,8,2,1,4)))
        gains = dict(zip(offers,(4,5,5,90,-3,0,1)))
        for budget in range(19):
            sets = (s for n in range(8) for s in combinations(offers,n))
            want = max(sum(gains[o] for o in s) for s in sets if sum(o.price for o in s)<=budget)
            got = allocate(offers,budget,gains.get,snapshot=PIN)
            self.assertEqual(sum(gains[o] for o in got), want)
            self.assertEqual(got,allocate(offers[::-1],budget,gains.get,snapshot=PIN))
            self.assertLessEqual(sum(o.price for o in got),budget)
            self.assertTrue(all(gains[o]>0 for o in got))
        greedy = allocate(offers,6,gains.get,snapshot=PIN,ratio=True)
        self.assertEqual(sum(gains[o] for o in greedy), 9)

    def test_ties_prefer_lower_cost_then_key(self):
        self.assertEqual(allocate((offer('z'),offer('b',1),offer('a',1)),2,
                                  lambda o:o.price,snapshot=PIN), (offer('a',1),offer('b',1)))
        self.assertEqual(allocate((offer('z'),offer('b',1),offer('a',1)),2,
                                  lambda o:1 if o.need.cue!='b' else 0,snapshot=PIN), (offer('a',1),))

    def test_invalid_or_stale(self):
        for price in (-1,0,True,1.1):
            with self.assertRaises(ValueError):
                offer(price=price)
        for budget,pin,items,value in ((True,PIN,(),1),(-1,PIN,(),1),(1,'0'*64,(offer(),),2),
                                       (4,PIN,(offer(),offer()),1),(2,PIN,(offer(),),float('nan')),
                                       (2,PIN,(offer(),),float('inf'))):
            with self.assertRaises(ValueError):
                allocate(items,budget,lambda _:value,snapshot=pin)
