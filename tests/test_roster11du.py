"""Independent three-person examples through the numerical host."""
from dataclasses import replace
from itertools import permutations
import unittest

import numpy as np

from vibeweights.assurance11do import Guarded, Veto
from vibeweights.environment import Environment
from vibeweights.event11dh import EventExpert, request
from vibeweights.feedback11dh import Book
from vibeweights.neighbors11dk import Neighbors
from vibeweights.reader11dm import Reader
from vibeweights.roles11dg import RoleReader
from vibeweights.triad11du import Bound, Head, parse


NAMES = ('Ada', 'Ben', 'Cora')
WORLD = 'garden'
RULES = (('Ben', 'helps', 'Cora', False), ('Cora', 'thanks', 'Ben', True))
REPORT = 'While Ada is away Ben helps Cora'
INVALID = (
    'Ben helps Cora',
    'While Ada is away Ben helps Ben',
    'While Ada is away Ben helps Cora near Ada',
    'While Ada is away Ben helps and greets Cora',
    'While Ada is away Ben never helps Cora',
)


class RosterHost(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        roles = RoleReader.fit([('Kay sees Tom', 'Kay', 'sees', 'Tom'),
                                ('Tom is the person Kay sees', 'Kay', 'sees', 'Tom')])
        cls.parent = Guarded(Reader(roles, Neighbors({'L unused': (1, 0)})), Veto())
        # No person or predicate from the new host request occurs in training.
        pool = ('Lia', 'Ian', 'Zoe')
        rows = [(parse(f'While {c} is away {a} greets {b}', pool), a, b)
                for c, a, b in permutations(pool)]
        cls.model = Head.fit(rows)
        cls.bound = Bound(cls.parent, cls.model, frozenset(NAMES))
        counts = np.zeros((32, 4), dtype='<u4')
        counts[9, 0] = 1
        cls.expert = EventExpert('gardenReader', WORLD, roles, counts, Book(WORLD, {}),
                                 observer=cls.bound)

    def test_inventory_and_query_order_do_not_assign_roles(self):
        for c, a, b in permutations(NAMES):
            text = f'While {c} is away {a} helps {b}'
            expected = (a, 'helps', b)
            for names in permutations(NAMES):
                self.assertEqual(self.model.predict(parse(text, names)), expected)
            for pair in permutations(NAMES, 2):
                self.assertEqual(self.bound.discover(text, pair),
                                 None if c in pair else expected, (text, pair))

    def test_malformed_report_cannot_fall_back_to_two_people(self):
        for text in INVALID:
            for pair in permutations(NAMES, 2):
                self.assertIsNone(self.bound.discover(text, pair), (text, pair))
        for names in (NAMES[:2], ('Ada', 'Ben', 'Ben'), NAMES + ('Roy',)):
            with self.assertRaises(ValueError):
                parse(REPORT, names)

    def observe(self, texts, rules=RULES, world=WORLD):
        goal = world, 'dh.conclusion'
        result = Environment([self.expert], {}).run(request(world, rules, False, texts), goal)
        self.assertFalse(result['faults'])
        self.assertIsNone(result['value'])
        self.assertEqual(len(result['facts']), 1)
        return result['hypotheses']

    def test_directed_proposal_only_in_installed_world(self):
        proposal = [dict(scope=WORLD, topic='dh.conclusion', source='gardenReader', values=(0,))]
        self.assertEqual(self.observe((REPORT,)), proposal)
        self.assertEqual(self.observe((REPORT,), world='forest'), [])
        self.assertEqual(self.observe(('While Ada is away Cora helps Ben',)), [])
        for text in INVALID:
            self.assertEqual(self.observe((REPORT, text)), [], text)
        for a, b in (('Ben', 'Ada'), ('Ada', 'Cora')):
            rules = ((a, 'helps', b, False), (b, 'thanks', a, True))
            self.assertEqual(self.observe((REPORT,), rules), [])

    def test_parent_alone_would_assign_the_absent_person(self):
        pair = ('Ada', 'Ben')
        self.assertEqual(self.parent.discover(REPORT, pair), ('Ben', 'helps', 'Ada'))
        self.assertIsNone(self.bound.discover(REPORT, pair))

    def test_occupation_can_be_a_bystander_but_never_a_named_participant(self):
        reader = replace(self.bound, occupations=frozenset({'baker'}))
        pair = ('Ben', 'Cora')
        text = 'While the baker is away Ben helps Cora'
        self.assertEqual(reader.route(text, pair), (('Ben', 'helps', 'Cora'), 'selected'))
        for malformed in ('While baker is away Ben helps Cora',
                          'While the baker is away Ben helps the baker',
                          'While Ada is away Ben helps Cora near the baker'):
            self.assertEqual(reader.route(malformed, pair), (None, 'invalid'))
        for anonymous in ('While Ada is away the baker helps Cora',
                          'While Ada is away Cora helps the baker'):
            self.assertEqual(reader.route(anonymous, ('Ada', 'Cora')), (None, 'other'))

    def test_no_retry_after_negative_or_uncertain_outcome(self):
        pair = ('Ben', 'Cora')
        self.assertEqual(self.bound.route(INVALID[-1], pair), (None, 'operator'))
        zeros = tuple((key, 0., 0., 0.) for key, *_ in self.model.weights)
        reader = replace(self.bound, model=replace(self.model, weights=zeros))
        self.assertEqual(reader.route(REPORT, pair), (None, 'uncertain'))

    def test_occupation_and_plural_noun_in_one_report(self):
        reader = Bound(self.parent, self.model, frozenset(), frozenset({'pilot'}))
        text = 'While the pilot is away Ben helps Cora near the cars'
        self.assertEqual(reader.discover(text, ('Ben', 'Cora')), ('Ben', 'helps', 'Cora'))
        self.assertIsNone(reader.discover(text.replace('helps', 'helps and greets'),
                                          ('Ben', 'Cora')))

    def test_old_reader_outside_inventory(self):
        pair = ('Ali', 'Roy')
        text = 'Roy greets Ali'
        self.assertEqual(self.parent.discover(text, pair), ('Roy', 'greets', 'Ali'))
        self.assertEqual(self.bound.route(text, pair), (self.parent.discover(text, pair), 'parent'))
        rules = (('Roy', 'greets', 'Ali', False), ('Ali', 'thanks', 'Roy', True))
        self.assertEqual(self.observe((text,), rules), [
            dict(scope=WORLD, topic='dh.conclusion', source='gardenReader', values=(0,))])

    def test_reader_mismatch_at_installation(self):
        other = RoleReader.fit([('Dan knows Eve', 'Dan', 'knows', 'Eve')])
        with self.assertRaises(ValueError):
            replace(self.expert, reader=other)
