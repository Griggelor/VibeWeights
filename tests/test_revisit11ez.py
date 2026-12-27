"""Reopening paid EV rows, independent of the EZ experiment and its exam."""
from dataclasses import replace
from hashlib import sha256
import json
from random import Random
import unittest
from unittest.mock import Mock

from scripts import value11ev as ev
from scripts import revisit11ez as ez
from vibeweights.credit11ep import Review, Trial
from vibeweights.experts11el import Council
from vibeweights.revisit11ez import choose, reopen, teach
from vibeweights.value11ev import Returns


def pin(raw):
    return sha256(raw).hexdigest()


def encode(doc):
    return json.dumps(doc, sort_keys=True, separators=(',', ':')).encode()


def capture(seed):
    recorded = []
    row = ev.play(None, 'swap', 'shared', seed,
                  capture=lambda model, journal: recorded.append((model, journal)))
    (model, journal), = recorded
    return model, row['turns'][-1][0], journal, row['state']


def open_copy(model, journal, delay=3):
    return reopen(model, pin(model), journal, pin(journal), delay=delay, price=2)


class RevisitTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = capture(200)
        cls.foreign = capture(201)
        cls.model, cls.model_pin, cls.journal, cls.journal_pin = cls.raw
        cls.parent = Council.unpack(cls.model, cls.model_pin)

    def test_exact_delay_and_alternative_teacher(self):
        def offers(delay):
            view = reopen(*self.raw, delay=delay, price=2)
            self.assertEqual((view.parent, view.reviews), (self.model_pin, self.journal_pin))
            for o in view.offers:
                self.assertEqual((o.need.snapshot, o.price), (view.branch.pin, 2))
            return {o.key: (o.source, o.channel, o.need.count) for o in view.offers}

        mature = {('port', 'novaaa'): ('alpha', 'left', 3),
                  ('port', 'novabb'): ('alpha', 'right', 16),
                  ('port', 'novaob'): ('beta', 'right', 13)}
        third = {('campus', 'novara'): ('beta', 'left', 1),
                 ('port', 'novarb'): ('beta', 'right', 14)}
        second = {('campus', 'novasb'): ('alpha', 'right', 2),
                  ('kitchen', 'novasb'): ('alpha', 'right', 1)}
        self.assertEqual(offers(4), mature)
        self.assertEqual(offers(3), mature | third)
        self.assertEqual(offers(2), mature | third | second)
        self.assertEqual(offers(1), offers(2))
        self.assertEqual(offers(20), {('port', 'novaaa'): ('alpha', 'left', 3)})
        self.assertFalse(offers(21))
        self.assertEqual(open_copy(self.model, self.journal, 21).branch.council.pack(), self.model)

    def test_unpaid_absent_and_all_other_answers_preserved(self):
        view = open_copy(self.model, self.journal)
        removed = {o.key for o in view.offers}
        history = self.parent.school.history
        self.assertEqual(view.branch.council.school.history,
                         tuple(r for r in history if (r[0], r[2]) not in removed))
        # Buy the two rows the stronger alternative can address. Repeating the
        # original answer must remain possible, even following a negative mark.
        plan = choose(view, self.journal, 6)
        self.assertEqual([o.key for o in plan], [('port', 'novabb'), ('port', 'novaaa')])
        old = {(w, q): term for w, _, q, _, term in history}
        answer = Mock(side_effect=lambda w, q, source: old[w, q])
        changed = teach(view, plan, 6, answer)
        self.assertEqual([call.args for call in answer.call_args_list],
                         [('port', 'novabb', 'alpha'), ('port', 'novaaa', 'alpha')])
        self.assertEqual(changed.council.school.history, view.branch.council.school.history +
                         tuple(('port', 'alpha', q, 1, old['port', q]) for q in ('novabb', 'novaaa')))
        for w, token in [('campus', 'seminar'), ('kitchen', 'herd'), ('port', 'anleger'), ('space', 'orbital')]:
            for q in self.parent.school.cues:
                key = w, q
                for council, missing in ((self.parent, set()), (view.branch.council, removed),
                                          (changed.council, removed - {o.key for o in plan})):
                    out = council.ask('tuition', token+' heute', q, 'doctor', 'pilot')
                    self.assertEqual(out.answer, None if key in missing else old.get(key))
        self.assertEqual(self.parent.pack(), self.model)

    def test_random_and_low_budgets(self):
        view = open_copy(self.model, self.journal)
        for budget in (0, 1, 2, 5, 6, 12):
            random_plan = choose(view, self.journal, budget, random_order=Random(5))
            self.assertEqual(len(random_plan), min(budget//2, 5))
            self.assertEqual(len(set(random_plan)), len(random_plan))
            self.assertTrue(set(random_plan) <= set(view.offers))
            self.assertEqual(choose(view, self.journal, budget, random_order=Random(5)), random_plan)
            self.assertEqual(len(choose(view, self.journal, budget)), min(budget//2, 2))
        empty = open_copy(self.model, self.journal, 21)
        self.assertEqual(choose(empty, self.journal, 6, random_order=Random(1)), ())
        self.assertIs(teach(empty, (), 6, self.fail), empty.branch)

    def test_plan_rejected_before_first_call(self):
        view = open_copy(self.model, self.journal)
        first, second = view.offers[:2]
        stale = open_copy(self.model, self.journal, 1).offers[0]
        teacher = Mock(return_value='doctor')
        for plan, budget in [((first, first), 6), ((first, second), 3),
                             ((first, replace(second, price=1)), 6),
                             ((first, replace(second, source='local')), 6),
                             ((first, stale), 6), ((first,), True),
                             ((first, replace(second, need=replace(second.need, cue='old'))), 6)]:
            with self.assertRaisesRegex(ValueError, 'unapproved repeat'):
                teach(view, plan, budget, teacher)
            teacher.assert_not_called()

    def test_second_call_failure_does_not_publish_prefix(self):
        view = open_copy(self.model, self.journal)
        plan = choose(view, self.journal, 6)
        before = view.branch.council.pack()
        for bad, kind in ((None, ValueError), ('unknown', ValueError), (OSError('lost'), OSError)):
            teacher = Mock(side_effect=['pilot', bad])
            with self.assertRaises(kind):
                teach(view, plan, 6, teacher)
            self.assertEqual(teacher.call_count, 2)
            self.assertEqual(view.branch.council.pack(), before)
            self.assertEqual(self.parent.pack(), self.model)
        changed = teach(view, plan, 6, lambda *_: 'doctor')
        self.assertEqual(changed.council.ask('tuition', 'anleger', 'novabb', 'doctor', 'pilot').answer,
                         'doctor')

    def test_foreign_assignment_and_wrong_pins(self):
        other, other_pin, foreign, foreign_pin = self.foreign
        for args in ((self.model, other_pin, self.journal, self.journal_pin),
                     (self.model, self.model_pin, self.journal, foreign_pin),
                     (other, other_pin, self.journal, self.journal_pin),
                     (self.model, self.model_pin, foreign, foreign_pin)):
            with self.assertRaises(ValueError):
                reopen(*args, delay=3, price=2)
        view = open_copy(self.model, self.journal)
        for order in (None, Random(45)):
            with self.assertRaises(ValueError):
                choose(view, foreign, 6, random_order=order)

    def test_rebound_owner_and_lesson_chain(self):
        doc = json.loads(self.journal)
        doc['events'][0][2] = 'alpha'
        with self.assertRaisesRegex(ValueError, 'ambiguous attribution'):
            open_copy(self.model, encode(doc))
        changed = json.loads(self.model)
        row = changed['school']['history'][-1]
        row[4] = 'pilot' if row[4] == 'doctor' else 'doctor'
        with self.assertRaisesRegex(ValueError, 'changed lesson'):
            open_copy(encode(changed), self.journal)
        with self.assertRaisesRegex(ValueError, 'unbound original'):
            open_copy(self.model, Returns('tuition', ('left', 'right')).pack())

    def test_review_revision_replaces_wrong_without_reteaching(self):
        base = ev.initial()
        active = base.revise(base.pin, 'tuition', 'campus', 'alpha', 'novaaa', 1, 'doctor')
        trial = Trial('tuition', 0, base.pin, active.pin, 'campus', 'novaaa')
        state = Returns('tuition', ('left', 'right'))
        state.register(trial, 'alpha', 'left')
        state.observe(0, [('campus', 'left')]*5)
        model = active.council.pack()
        self.assertEqual(open_copy(model, state.pack(), 1).branch, active)
        state.review(Review(trial.key, 1, 1, 0, 5))
        self.assertEqual(open_copy(model, state.pack(), 1).branch, base)
        state.observe(1, [])
        self.assertEqual(open_copy(model, state.pack(), 3).branch, active)
        state.observe(2, [])
        self.assertEqual(open_copy(model, state.pack(), 3).branch, base)
        state.review(Review(trial.key, 2, 3, 5, 0))
        repaired = open_copy(model, state.pack(), 3)
        self.assertEqual((repaired.offers, repaired.branch), ((), active))

    def test_invalid_terms(self):
        for delay, price in ((True, 2), (3, False), (0, 2), (3, 0), (1.0, 2), (1, -1)):
            with self.assertRaises(ValueError):
                reopen(*self.raw, delay=delay, price=price)
        view = open_copy(self.model, self.journal)
        for budget in (True, 1.0, -1):
            for order in (None, Random(2)):
                with self.assertRaises(ValueError):
                    choose(view, self.journal, budget, random_order=order)

    def test_scheduled_correction_not_yet_consumed(self):
        # The former three-round rule can see a false accusation just
        # before the scheduled correction. Preserve both measurements.
        base = ev.initial()
        current = base.revise(base.pin, 'tuition','campus','alpha','novaaa',1,'doctor')
        trial = Trial('tuition',0,base.pin,current.pin,'campus','novaaa')
        r = Returns('tuition',('left','right'))
        r.register(trial,'alpha','left')
        r.observe(0,[('campus','left')])
        r.review(Review(trial.key,1,1,0,1))
        r.observe(1,[])
        r.observe(2,[])
        model = current.council.pack()
        self.assertEqual(open_copy(model,r.pack(),3).branch,base)
        self.assertEqual(open_copy(model,r.pack(),4).branch,current)
        r.review(Review(trial.key,2,3,1,0))
        r.observe(3,[])
        self.assertEqual(open_copy(model,r.pack(),4).branch,current)

    def test_full_training_before_new_exam(self):
        from unittest.mock import patch
        row = ev.play(None,'swap','shared',200)
        frozen = dict(seed=200,binding=row['binding'],state=row['state'],model=row['turns'][-1][0])
        def observed(seed,turn,group,stream):
            self.assertEqual(stream,5)
            return traffic(seed,turn,group,stream)
        traffic = ev.visits
        with patch.object(ev,'visits',observed), patch.object(ez,'second',wraps=ez.second) as teacher:
            manifest,models = ez.train_one(frozen,'swap',200)
            total = 0
            for condition in manifest['conditions'].values():
                for arm,info in condition['arms'].items():
                    total += len(info['calls'])
                    self.assertLessEqual(len(info['calls']),3)
                    self.assertIn(info['model'],models)
                    if arm in ('parent','immediate','mature','settled'):
                        self.assertFalse(info['calls'])
            self.assertEqual(teacher.call_count,total)
        with self.assertRaises(ArithmeticError):
            ez.train_one(dict(frozen,binding='0'*64),'swap',200)
