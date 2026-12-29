"""GE fault injection and one genuine, instrumented entry-point run."""
from collections import Counter
from dataclasses import replace
import json
from unittest import TestCase
from unittest.mock import patch

from scripts import transfer11ge as lab
from vibeweights import transfer11ge as ge
from vibeweights.assess11fa import pin


class ImportTests(TestCase):
    def setUp(self):
        self.local = ge.fz.rows(dict.fromkeys(ge.WORDS, 5))
        self.base = ge.Receiver('abc', self.local)

    def test_exact_bytes_and_no_preview(self):
        reads = []

        class Spy(dict):
            def __getitem__(self, key):
                reads.append(key)
                return super().__getitem__(key)

        words = ('diagnose', 'betrieb')
        payload = ge.wire(Spy(diagnose=24, betrieb=-24, wartung=777), words)
        self.assertEqual(reads, list(words))
        self.assertEqual(payload, b'\x02\x30\x01\x00')
        for data in (payload[:-1], payload + b'\x00', payload[::-1], payload[:2]*2, bytearray(payload)):
            with self.assertRaises(ValueError):
                ge.decode(data, words)
        for key in ((), words*2, list(words), ('heute',), ('other',)):
            with self.assertRaises(ValueError):
                ge.wire({}, key)
        for invalid in (False, 1.0, -25, '1'):
            with self.assertRaises(ValueError):
                ge.wire({'betrieb': invalid}, ('betrieb',))

    def test_more_sources_and_revocation_in_different_orders(self):
        def add(state, name):
            words = ('wartung',)
            data = ge.wire({'wartung': 4}, words)
            approval = state.approve('receive', name, words, data.hex())
            return state.receive(name, words, data, approval)
        state = self.base
        for invalid in ('', ' ', ' foreign', 'a\nb', True):
            with self.assertRaises(ValueError):
                add(state, invalid)
        names = ('A', 'B', 'C', 'Werkstatt-14/v3')
        for name in names:
            state = add(state, name)
        self.assertEqual(dict(json.loads(state.head())[1])['wartung'], 1_000_005)
        restored = ge.Receiver.restore(state.pack(), pin(state.pack()))
        for name in names:
            state = state.withdraw(name, 'wartung')
            with self.assertRaises(ValueError):
                add(state, name)
        for name in reversed(names):
            restored = restored.withdraw(name, 'wartung')
        self.assertEqual(state.pack(), restored.pack())
        self.assertEqual(state.head(), self.base.head())
        with self.assertRaises(ValueError):
            state.withdraw('A', 'wartung')

    def test_bad_evidence_never_updates_local_or_history(self):
        good = tuple((w+' '+ge.TIMES[i//2], 'geprueft', 0) for i, w in enumerate(ge.WORDS))*2
        for attempt in (list(good), good[:-1], good+(good[0],),
                        (good[-1],)+good[1:], (list(good[0]),)+good[1:]):
            with self.assertRaises(ValueError):
                self.base.advance(self.local, attempt, self.base.approve('advance', self.local, attempt))
        for field, value in ((0, 'betrieb morgen'), (0, 'abc heute'), (1, 'other'),
                             (2, False), (2, -1), (2, 2)):
            row = list(good[0])
            row[field] = value
            block = (tuple(row),)+good[1:]
            with self.assertRaises(ValueError):
                ge.ballot(block)
        first = lab.advance(self.base, self.local, good)
        self.assertEqual(first.head(), self.base.head())
        self.assertNotEqual(first.pack(), self.base.pack())
        with self.assertRaises(ValueError):
            replace(first, entries=(('A', 'wartung', 0, 1),))
        with self.assertRaises(ValueError):
            replace(first, local=tuple(map(list, first.local)))
        data = first.pack() + b' '
        with self.assertRaises(ValueError):
            ge.Receiver.restore(data, pin(data))


class EndToEnd(TestCase):
    def test_only_confirmed_starts_and_reference(self):
        for starts in ([], (14001, 14001), [14000], [14033], [14001.0], {14001}):
            with self.assertRaises(ValueError):
                lab.run(starts)
        with patch.object(lab, 'GD_PIN', '0'*64):
            with self.assertRaisesRegex(ArithmeticError, 'unconfirmed GD'):
                lab.reference()

    def test_reference_path_and_real_contacts(self):
        counts, original = Counter(), lab.ft.purchase

        def purchase(host, *args, **kwargs):
            counts[host.revision] += 1
            return original(host, *args, **kwargs)

        owners = set()
        admit = lab.admit

        def issue(owner, *args, **kwargs):
            owners.add(owner)
            return admit(owner, *args, **kwargs)

        with patch.object(lab.ft, 'purchase', purchase), patch.object(lab, 'admit', issue), \
                patch.object(lab, 'token_urlsafe', side_effect=['x', 'y', 'z', 't']):
            result = lab.run([14001])
        self.assertEqual(owners, {'x', 'y', 'z', 't'})
        self.assertEqual(sorted(counts.values()), [8]*4 + [32]*4 + [16*8*12])
        self.assertEqual(result['basis'], 'vote')
        self.assertEqual(len(result['rows']), 8)
        for row in result['rows']:
            self.assertEqual(len(bytes.fromhex(row[4])), row[2])
            self.assertEqual(len(row[6]), 12)
            prior, current = (int(row[8][i], 16) for i in (4, -1))
            self.assertEqual(int(row[9], 16), current & ~prior)
            self.assertEqual(int(row[10], 16), prior & ~current)
        for _, _, size, old, directed, overlap in result['withdrawals']:
            self.assertEqual(old+directed, size//2)
            self.assertLessEqual(overlap, directed)
