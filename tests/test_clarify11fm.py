"""Integration and counterexamples for the optional FM experiment."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from scripts import clarify11fm as lab
from vibeweights import clarify11fm as fm


class Questions(unittest.TestCase):
    def test_choice_learns_negative_answers_and_can_reverse(self):
        no, yes, missing = (False, False), (True, True), (None, None)
        first = ('outside', no, missing)
        other = ('outside', missing, yes)
        self.assertEqual(fm.choose('outside', [first]), 'relation')
        self.assertEqual(fm.choose('outside', [other]), 'residual')
        for samples in ([], [first, other], [other, first], [('outside', (False, True), missing)]):
            self.assertIsNone(fm.choose('outside', samples))
        self.assertIsNone(fm.choose('open_scope', [first]))
        with self.assertRaises(ValueError):
            fm.choose('outside', [('outside', (1, 1), missing)])

    def setUp(self):
        fh = lab.fh
        (parent, _, eq, ew), _ = fh.ew.teach(fh.TOPICS[0], False)
        base = fh.replay(ew, lab.pin(ew), eq, lab.pin(eq), parent)
        reviews = tuple(lab.Review(w+' probe verlegt', w == 'ton', t)
                        for w in ('ofen', 'ton') for t in ('beta', 'delta'))
        self.reader = fh.readers(base, reviews, lab.ROOTS)[0]
        self.rev = lab.pin(fh.encode(lab.pin(ew), reviews))
        self.text = 'ofen sichtung gelungen'
        self.focus = fm.inspect(self.reader, self.rev, lab.S, self.text, lab.C)[2]

    def grant(self, votes=(True, True), roots=lab.ROOTS):
        raw = fm.record(self.focus, 'relation', votes, roots)
        return raw, lab.pin(raw)

    def use(self, text, receipt, roots=lab.ROOTS, rev=None):
        return fm.apply(self.reader, rev or self.rev, lab.S, text, lab.C, receipt, roots)

    def test_order_and_context(self):
        ticket = self.grant()
        self.assertEqual(self.use('sichtung gelungen ofen', ticket), ('assistant', 'clarified', 1))
        for text in ('ton sichtung gelungen', 'ofen gelungen sichtung', 'ofen sichtung entfallen'):
            with self.assertRaisesRegex(ValueError, 'different context'):
                self.use(text, ticket)
        with self.assertRaisesRegex(ValueError, 'different context'):
            self.use(self.text, ticket, rev='a'*64)
        self.assertEqual(self.use(self.text, None), (None, 'unasked', 1))

    def test_confirmation_must_address_the_pair(self):
        text = 'ofen sichtung entfallen'
        focus = fm.inspect(self.reader, self.rev, lab.S, text, lab.C)[2]
        raw = fm.record(focus, 'residual', (True, True), lab.ROOTS)
        self.assertEqual(self.use(text, (raw, lab.pin(raw))), (None, 'unconfirmed', 1))

    def test_outside_grammar_still_follows_fh(self):
        for text in ('sichtung ofen entfallen', 'ofen sichtung entfallen heute'):
            self.assertEqual(self.use(text, None), ('assistant', 'outside', 1))

    def test_untrusted_or_missing_vote(self):
        for votes in ((True, False), (None, True), (False, False), (None, None)):
            self.assertEqual(self.use(self.text, self.grant(votes))[0], None)
        common = (('ancestor', 'beta'), ('ancestor', 'delta'))
        self.assertIsNone(self.use(self.text, self.grant(roots=common), common)[0])
        with self.assertRaises(ValueError):
            self.use(self.text, self.grant(), common)
        with self.assertRaises(ValueError):
            self.grant((1, True))
        raw, digest = self.grant()
        with self.assertRaisesRegex(ValueError, 'pin'):
            self.use(self.text, (raw+b' ', digest))

    def test_protected_fh_decisions(self):
        for text in ('ofen probe verlegt', 'ofen probe vertagt', 'ofen probe verschoben',
                     'ofen ton', 'kein ofen', 'ton probe verlegt'):
            result, path = self.reader.decide(lab.S, text, lab.C)
            self.assertEqual(self.use(text, self.grant()), (result.answer, path, result.calls))

    def test_fi_rebind_blocks_old_grant_and_stale_observation(self):
        fi = lab.fi
        with TemporaryDirectory() as tmp:
            reg, (first, _), gate, v = fi.setup(Path(tmp), False, fi.Head.unpack(
                fi.HEAD.read_bytes(), fi.EXPECTED))
            after = gate.withdraw(first.bind(reg, v))
            group = fi.Scope(withdrawn=(first.member,))
            view = group.bind(reg, group.read(reg))
            focus = fm.inspect(view, None, lab.S, 'rad brennschale', lab.C)[2]
            wrong = fm.record(focus, 'relation', (True, True), lab.ROOTS)
            with self.subTest(form='relation'):
                self.assertEqual(fm.apply(view, None, lab.S, 'rad brennschale', lab.C,
                                          (wrong, lab.pin(wrong)), lab.ROOTS),
                                 (None, 'unconfirmed', 1))
            raw = fm.record(focus, 'residual', (True, True), lab.ROOTS)

            def read(snapshot, text):
                return fm.apply(snapshot, None, lab.S, text, lab.C, (raw, lab.pin(raw)), lab.ROOTS)

            self.assertEqual(read(view, 'brennschale rad'), ('manager', 'clarified', 2))
            self.assertIsNone(group.observe(reg, lab.S, 'brennschale rad', lab.C)[0].answer)
            successor = fi.successor(v.portfolio.branch.base, 'assistant', 'manager')
            gate.admit(after, successor, after.portfolio.generations)
            stale = group.read(reg)
            with self.assertRaisesRegex(ValueError, 'unverified'):
                read(stale, 'brennschale rad')
            active = group.bind(reg, stale)
            with self.assertRaisesRegex(ValueError, 'different context'):
                read(active, 'brennschale rad')
            self.assertEqual(read(active, 'ton rad'), (None, 'conflict', 0))

    def test_end_to_end_and_cost(self):
        with TemporaryDirectory() as tmp:
            trial = lab.trial(Path(tmp), True)
        result = trial['totals']
        self.assertEqual(result['learned']['groups'], result['rule']['groups'])
        self.assertEqual(result['learned']['costs']['training'], 16)
        self.assertEqual(result['learned']['costs']['contacts'], 28)
        self.assertEqual(result['learned']['costs']['calls'], 19)
        self.assertEqual(result['learned']['groups']['irrelevant']['right'], 3)
        self.assertEqual(result['learned']['groups']['unknown']['right'], 4)
        self.assertEqual(result['continue']['groups']['unknown']['wrong'], 4)
        self.assertEqual(result['both_wrong']['groups']['ambiguous']['wrong'], 3)
        for arm in ('withdrawn', 'disagree', 'alias'):
            self.assertEqual(result[arm]['groups'], result['hold']['groups'])
