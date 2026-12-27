"""Closed registry tests. A fixed head isolates intake from role learning."""
from dataclasses import replace
from itertools import permutations
import unittest

from vibeweights.assurance11do import Guarded, Veto
from vibeweights.intake11ec import Intake
from vibeweights.neighbors11dk import Neighbors
from vibeweights.reader11dm import Reader
from vibeweights.roles11dg import RoleReader
from vibeweights.triad11du import Bound, Head


PAIR = ('Eve', 'Jan')
EVENT = ('Eve', 'thanks', 'Jan')
NAMED = 'While Tia is away Eve thanks Jan'
TITLE = 'While the baker is away Eve thanks Jan'


class IntakeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        roles = RoleReader.fit([('Kay sees Tom', 'Kay', 'sees', 'Tom')])
        guard = Guarded(Reader(roles, Neighbors({'L unused': (1, 0)})), Veto())
        # Bystander, actor, recipient. Intentionally blind to the actual words.
        head = Head((('index 0', 0., 0., 1.), ('index 1', 1., 0., 0.),
                     ('index 2', 0., 1., 0.)), .25, False)
        cls.bound = Bound(guard, head, frozenset(('Eve', 'Jan', 'Tia', 'Joe')),
                          frozenset(('baker', 'pilot')))
        cls.intake = Intake(cls.bound)

    def test_title_dispatch_is_per_report(self):
        text = 'Tia is the pilot and Eve is the baker and the baker thanks Jan'
        self.assertEqual(self.bound.route(text, PAIR), (None, 'invalid'))
        for pair in permutations(PAIR):
            self.assertEqual(self.intake.route(TITLE, pair), (EVENT, 'anonymous'))
            self.assertEqual(self.intake.route(text, pair), (EVENT, 'named'))
            self.assertEqual(self.intake.route(NAMED, pair), (EVENT, 'named'))
            self.assertEqual(self.intake.discover(TITLE, pair), EVENT)
        self.assertIs(self.intake.reader, self.bound.reader)
        self.assertEqual(self.intake.route(NAMED, ('Tia', 'Jan')), (None, 'other'))
        self.assertEqual(self.intake.route('While Tia is away a pilot thanks Jan',
                                           ('Tia', 'Jan')), (None, 'other'))

    def test_assigned_title_is_not_an_anonymous_third(self):
        for text in ('Eve is the baker and Eve thanks Jan',
                     'Eve is the baker and Jan thanks Eve',
                     'Eve is the baker and Jan thanks the baker',
                     'With Eve as a pilot Jan thanks someone',
                     'Eve is the baker and Jan thanks someone'):
            self.assertEqual(self.intake.route(text, PAIR), (None, 'invalid'), text)

    def test_missing_and_additional_names(self):
        fourth = 'Ona and Tia watch while Eve thanks Jan'
        self.assertEqual(self.bound.discover(fourth, PAIR), EVENT)
        for text in (fourth, fourth.replace('Ona', 'Joe'), 'While Ona is away Eve thanks Jan',
                     'Ona and the baker watch while Eve thanks Jan', NAMED+' by Ona',
                     NAMED+' near the baker', NAMED+' by Joe', NAMED+' by Tia',
                     'While the baker and the pilot watch Eve thanks Jan',
                     'While the dentist is away Eve thanks Jan', 'Eve thanks Jan',
                     'While Anonymous is away Eve thanks Jan', TITLE.replace('the ', '')):
            self.assertEqual(self.intake.route(text, PAIR), (None, 'invalid'), text)

    def test_query_cannot_complete_registry_or_activate_parent(self):
        missing = replace(self.bound, registry=frozenset(('Tia', 'Eve')))
        self.assertEqual(missing.discover(NAMED, PAIR), EVENT)
        self.assertEqual(Intake(missing).route(NAMED, PAIR), (None, 'invalid'))
        empty = Intake(replace(self.bound, registry=frozenset()))
        self.assertEqual(empty.route('Eve thanks Jan', PAIR), (None, 'invalid'))
        for names in (PAIR[:1], ('Jan', 'Jan'), ('Eve', 'Joe'), ([], 'Jan'), list(PAIR)):
            self.assertEqual(self.intake.route(NAMED, names), (None, 'invalid'))
        with self.assertRaises(ValueError):
            Intake(self.bound.parent)

    def test_operator_before_title_masking_and_no_retry(self):
        for text in ('Tia is not the baker and Eve thanks Jan',
                     'While the baker is away Eve never thanks Jan',
                     'Even without Tia Eve thanks Jan', 'Instead of Tia Eve thanks Jan'):
            self.assertEqual(self.intake.route(text, PAIR), (None, 'operator'), text)
        bad = Intake(replace(self.bound, occupations=frozenset({'never'})))
        self.assertEqual(bad.route('While the never is away Eve thanks Jan', PAIR),
                         (None, 'operator'))
        silent = Intake(replace(self.bound, model=replace(self.bound.model, margin=10.)))
        for text in (TITLE, NAMED):
            self.assertEqual(silent.route(text, PAIR), (None, 'uncertain'))
