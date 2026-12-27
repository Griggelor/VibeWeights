"""Simulated origins, ordered pairs, immutable withdrawal and hostile snapshots."""
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from vibeweights.feedback11dh import Book


SOURCES = {'reader': 'page', 'copy': 'page', 'witness': 'field', 'other': 'sample'}
PAIR = ('pushes', 'shoves')


class Feedback(unittest.TestCase):
    def setUp(self):
        self.base = Book('trial', SOURCES)
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)/'feedback.json'

    def restored(self, book):
        raw = book.pack()
        self.path.write_bytes(raw)
        replay = Book.load(self.path, sha256(raw).hexdigest())
        self.path.unlink()
        self.assertEqual(raw, replay.pack())
        return replay

    def test_all_81_source_patterns_and_order_independence(self):
        for values in product((None, True, False), repeat=4):
            rows = [(k, v) for k, v in zip(SOURCES, values) if v is not None]
            votes = {v for _, v in rows}
            # Page and its copy count jointly. With no page both other origins are needed.
            page = values[0] is not None or values[1] is not None
            enough = sum((page, values[2] is not None, values[3] is not None)) >= 2
            expected = next(iter(votes)) if len(votes) == 1 and enough else None
            a = self.base
            b = Book('trial', dict(reversed(SOURCES.items())))
            for source, value in rows:
                a = a.tell('trial', source, PAIR, value)
            for source, value in reversed(rows):
                b = b.tell('trial', source, PAIR, value)
            self.assertIs(a.resolve(PAIR), expected, values)
            self.assertIs(a.resolve(PAIR[::-1]), None)
            self.assertEqual(a.pack(), b.pack())

    def test_no_aliases_or_revival_after_withdrawal(self):
        sources = dict(SOURCES)
        root = Book('trial', sources)
        sources['copy'] = 'another'
        with self.assertRaises(TypeError):
            root.sources['reader'] = 'edited'
        with self.assertRaises(AttributeError):
            root.scope = 'edited'
        one = root.tell('trial', 'reader', PAIR, True)
        copies = one.tell('trial', 'copy', PAIR, True)
        self.assertIsNone(copies.resolve(PAIR))
        active = copies.tell('trial', 'witness', PAIR, True)
        pin = sha256(active.pack()).hexdigest()
        removed = self.restored(active.withdraw('trial', 'witness', PAIR))
        self.assertEqual(removed.pack(), copies.pack())
        self.assertIsNone(removed.resolve(PAIR))
        with self.assertRaises(ValueError):
            removed.withdraw('trial', 'witness', PAIR)
        changed = removed.tell('trial', 'witness', PAIR, False)
        self.assertIsNone(changed.resolve(PAIR))
        clean = changed.withdraw('trial', 'copy', PAIR).withdraw('trial', 'reader', PAIR)
        new = self.restored(clean.tell('trial', 'reader', PAIR, False))
        self.assertIs(new.resolve(PAIR), False)
        self.assertIs(active.resolve(PAIR), True)
        self.assertIsNone(root.resolve(PAIR))
        self.path.write_bytes(new.pack())
        with self.assertRaises(ValueError):
            Book.load(self.path, pin)

    def test_scope_and_order_are_distinct(self):
        active = self.base
        for source in ('reader', 'witness'):
            active = active.tell('trial', source, PAIR, False)
            active = active.tell('trial', source, PAIR[::-1], True)
        restored = self.restored(active.withdraw('trial', 'reader', PAIR))
        self.assertIsNone(restored.resolve(PAIR))
        self.assertIs(restored.resolve(PAIR[::-1]), True)
        for scope, source in [('other', 'reader'), ('trial', 'unknown')]:
            with self.assertRaises(ValueError):
                self.base.tell(scope, source, PAIR, True)
            with self.assertRaises(ValueError):
                active.withdraw(scope, source, PAIR)
        for verdict in (True, False):
            with self.assertRaises(ValueError):
                active.tell('trial', 'reader', PAIR, verdict)

    def test_strict_types_and_endpoint_lengths(self):
        for scope, sources in [('', SOURCES), ('trial', {'x': 1}), ('trial', {'bad id': 'x'}),
                               ('trial', {'valid': 'bad group'}), ('trial', [('a', 'b')])]:
            with self.assertRaises(ValueError):
                Book(scope, sources)
        for pair in (('go', 'go'), ('Go', 'go'), ('', 'go'), ('é', 'go'), ['go', 'goes'],
                     ('go',), ('go', 'a'*65), ('go', None), 'ab'):
            with self.assertRaises(ValueError):
                self.base.resolve(pair)
            with self.assertRaises(ValueError):
                self.base.tell('trial', 'reader', pair, True)
        for value in (0, 1, None, 'true', 1.):
            with self.assertRaises(ValueError):
                self.base.tell('trial', 'reader', PAIR, value)
        self.restored(self.base.tell('trial', 'reader', ('x', 'a'*64), False))
        self.restored(self.base)

    def test_rehashed_malformed_records_are_not_votes(self):
        book = self.base.tell('trial', 'reader', PAIR, True)
        raw = book.pack()
        data = json.loads(raw)
        row = data['votes'][0]
        malformed = [raw.replace(b'"scope":', b'"scope":"trial","scope":'), raw + b' ', b'[]',
                     b'{"a":NaN}', b'['*2000 + b']'*2000]
        for extra in [dict(schema='other'), dict(history=[]), dict(sources={}), dict(votes=None),
                      dict(votes=[row, row]), dict(votes=[row, [*row[:3], False]]),
                      dict(votes=[[*row[:3], 1]]), dict(votes=[row[:3]]),
                      dict(votes=[['go', 'go', 'reader', False]])]:
            malformed.append(json.dumps(data | extra, sort_keys=True, separators=(',', ':')).encode())
        for blob in malformed:
            self.path.write_bytes(blob)
            with self.assertRaises(ValueError):
                Book.load(self.path, sha256(blob).hexdigest())
