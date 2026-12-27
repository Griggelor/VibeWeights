"""Independent root-pair oracle, correction sequences and restart challenges."""
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from vibeweights.corroborate11dn import Ledger


ROOTS = {'a': ('x', 'y'), 'b': ('y', 'z'), 'c': ('x', 'z'), 'd': ('z',)}
WORLD = 'lab'
KEY = 'event-1'


class Corroboration(unittest.TestCase):
    def setUp(self):
        self.base = Ledger(WORLD, ROOTS)

    def test_only_a_and_d_have_disjoint_roots(self):
        # The first three have no common root overall, yet every pair overlaps.
        for a, b, c, d in product((False, True, None), repeat=4):
            votes = a, b, c, d
            book = self.base
            for source, value in zip('abcd', votes):
                if value is not None:
                    book = book.tell(WORLD, source, KEY, value, 1)
            expected = a if a is d and b in (None, a) and c in (None, a) else None
            self.assertIs(book.resolve(KEY), expected, votes)

    def test_inventory_and_key_are_host_supplied(self):
        roots = {'a': ('shared',), 'b': ('shared',)}
        book = Ledger(WORLD, roots)
        roots['b'] = ('invented',)
        with self.assertRaises(TypeError):
            book.origins['b'] = ('invented',)
        book = book.tell(WORLD, 'a', KEY, True, 1).tell(WORLD, 'b', KEY, True, 1)
        self.assertIsNone(book.resolve(KEY))
        # Deliberately lying host. The local rule cannot detect a false declaration.
        lied = Ledger(WORLD, roots).tell(WORLD, 'a', KEY, True, 1)
        self.assertIsNone(lied.tell(WORLD, 'b', 'event-2', True, 1).resolve(KEY))
        self.assertIs(lied.tell(WORLD, 'b', KEY, True, 1).resolve(KEY), True)

    def test_revision_and_withdrawal_survive_later_teaching(self):
        first = self.base.tell(WORLD, 'a', KEY, True, 1).tell(WORLD, 'd', KEY, True, 1)
        raw = first.pack()
        self.assertIsNone(self.read(first.withdraw(WORLD, "a", KEY, 2).pack()).resolve(KEY))
        dissent = first.tell(WORLD, "b", KEY, False, 1)
        self.assertIs(dissent.withdraw(WORLD, "b", KEY, 2).resolve(KEY), True)
        conflict = first.tell(WORLD, 'a', KEY, False, 4)
        later = conflict.tell(WORLD, 'a', 'lesson', False, 1).tell(WORLD, 'd', 'lesson', False, 1)
        revoked = later.withdraw(WORLD, 'a', KEY, 5)
        restored = self.read(revoked.pack())
        self.assertEqual(restored, revoked)
        self.assertEqual(first.pack(), raw)
        self.assertIs(first.resolve(KEY), True)
        for book in conflict, later, revoked, restored:
            self.assertIsNone(book.resolve(KEY))
        self.assertIs(restored.resolve('lesson'), False)
        for revision in 1, 4, 5:
            with self.assertRaises(ValueError):
                restored.tell(WORLD, 'a', KEY, True, revision)
            with self.assertRaises(ValueError):
                restored.withdraw(WORLD, 'a', KEY, revision)
        self.assertIs(restored.tell(WORLD, 'a', KEY, True, 6).resolve(KEY), True)
        with self.assertRaises(ValueError):
            self.read(raw, sha256(revoked.pack()).hexdigest())

    def test_early_withdrawal_and_invalid_events(self):
        book = self.base.withdraw(WORLD, 'a', KEY, 3)
        for revision in (False, True, 0, -1, 1.0, 2, 3, 2**64):
            with self.assertRaises(ValueError):
                book.tell(WORLD, 'a', KEY, False, revision)
        for value in (0, 1, None, 'false'):
            with self.assertRaises(ValueError):
                book.tell(WORLD, 'a', KEY, value, 4)
        for args in (('other', 'a', KEY), (WORLD, 'e', KEY), (WORLD, 'a', 'invalid key')):
            with self.assertRaises(ValueError):
                book.tell(*args, True, 4)
            with self.assertRaises(ValueError):
                book.withdraw(*args, 4)
        for roots in ((), ('x', 'x'), ('',), 'x', ['x'], (None,)):
            with self.assertRaises(ValueError):
                Ledger(WORLD, {'a': roots})

    def read(self, raw, pin=None):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / 'ledger.json'
            path.write_bytes(raw)
            return Ledger.load(path, pin if pin is not None else sha256(raw).hexdigest())

    def test_canonical_inventory_and_invalid_repinned_snapshots(self):
        reverse = {s: roots[::-1] for s, roots in reversed(ROOTS.items())}
        self.assertEqual(self.base.pack(), Ledger(WORLD, reverse).pack())
        raw = self.base.withdraw(WORLD, 'b', KEY, 3).pack()
        data = json.loads(raw)
        for change in (dict(schema='other'), dict(extra=False), dict(origins={'b': 'z'}),
                       dict(origins={'b': []}), dict(origins={'b': ['z', 'z']}),
                       dict(origins={'b': ['z', 'a']}), dict(history={}),
                       dict(history=[['b', KEY, 3, 0]]), dict(history=[['b', KEY, True, None]]),
                       dict(history=[['fake', KEY, 1, True]]), dict(history=[[]]),
                       dict(history=data['history'] + [['b', KEY, 2, True]])):
            with self.assertRaises(ValueError, msg=change):
                self.read(json.dumps(data | change, sort_keys=True, separators=(',', ':')).encode())
        for corrupt in (raw + b' ', raw[:-1], b'{"scope":"lab",' + raw[1:], b'[]'):
            with self.assertRaises(ValueError):
                self.read(corrupt)
