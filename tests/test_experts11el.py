"""EL controls. Observe actual lexical calls independently of dispatch metadata."""
from dataclasses import replace
from hashlib import sha256
import json
from unittest import TestCase
from unittest.mock import patch

from scripts import council11el as lab
from vibeweights.alias11ef import Lexicon
from vibeweights.experts11el import Council
from vibeweights.triad11du import parse
from vibeweights.world11eh import School


def load(raw):
    return Council.unpack(raw, sha256(raw).hexdigest())


def frame(cue='amber'):
    return parse('With Emil as the cook and Lara as the pilot Omar greets the '+cue,
                 ('Emil', 'Lara', 'Omar'))


class CouncilTest(TestCase):
    def setUp(self):
        self.c = lab.model()
        self.query = ('labor', 'mole', 'amber', 'pilot', 'cook')

    def test_calls_are_real_and_owned(self):
        seen = []
        choose = Lexicon.choose

        def track(head, *args):
            seen.append(head)
            return choose(head, *args)

        with patch.object(Lexicon, 'choose', track):
            for c, owner, who in [(self.c, 'hafen', 'Emil'),
                                  (self.c.swap_for_control('hafen', 'klinik'), 'klinik', 'Lara')]:
                seen.clear()
                r = c.infer(lab.parent(), 'labor', 'mole', frame())
                self.assertEqual((r.world, r.expert, r.answer, r.calls),
                                 ('hafen', owner, ('Omar', 'greets', who), 1))
                self.assertEqual(len(seen), 1)
                self.assertIs(seen[0], dict(c.heads)[owner])
            seen.clear()
            for text in ('not mole', 'mole visite', None, 'abends'):
                self.assertIsNone(self.c.infer(lab.parent(), 'labor', text, frame()).answer)
            self.assertEqual(self.c.remove('hafen').ask(*self.query).reason, 'absent')
            self.assertEqual(seen, [])

    def test_parent_path_and_guard(self):
        parent = lab.parent()
        for c in (self.c, Council(self.c.school)):
            for cue in ('pilot', 'former'):
                f = frame(cue)
                r = c.infer(parent, 'labor', 'mole', f)
                self.assertEqual((r.answer, r.reason), parent.infer(f))
                self.assertEqual(r.calls, 0)
            blocked = c.infer(parent, 'labor', 'mole', frame('not'))
            self.assertEqual((blocked.reason, blocked.calls, blocked.answer), ('operator', 0, None))
            self.assertIsNone(c.infer(parent, 'labor', 'mole', frame('ruby')).answer)
        bad = School('labor', self.c.school.router, lab.TERMS, ('former',), ('a',))
        with self.assertRaisesRegex(ValueError, 'reserved'):
            Council.from_school(bad).infer(parent, 'labor', 'mole', frame('former'))

    def test_revisions_while_offline(self):
        removed = self.c.remove('hafen')
        offline = removed.record('labor', 'hafen', 'a', 'amber', 2, 'pilot')
        self.assertIsNone(offline.ask(*self.query).answer)
        renewed = load(offline.pack()).install('hafen')
        self.assertEqual(renewed.ask(*self.query).answer, 'pilot')
        self.assertEqual(self.c.ask(*self.query).answer, 'cook')
        self.assertEqual(renewed.remove('hafen').heads, removed.heads)
        with self.assertRaises(ValueError):
            renewed.record('labor', 'hafen', 'a', 'amber', 2, None)
        retracted = renewed.record('labor', 'hafen', 'a', 'amber', 3, None)
        self.assertIsNone(load(retracted.pack()).ask(*self.query).answer)

    def test_invariants(self):
        for wiring in ([('hafen', 'hafen')], (('hafen', 'klinik'),), (('new', 'new'),),
                       (('hafen', 'hafen'),)*2, tuple(reversed(self.c.wiring))):
            with self.assertRaises(ValueError):
                replace(self.c, wiring=wiring)
        swapped = self.c.swap_for_control('hafen', 'werk')
        self.assertEqual(swapped.swap_for_control('werk', 'hafen'), self.c)
        for action in (swapped.pack, lambda: swapped.remove('werk'), lambda: self.c.install('werk'),
                       lambda: self.c.install('new'), lambda: self.c.swap_for_control('werk', 'werk'),
                       lambda: self.c.ask('other', *self.query[1:]), lambda: self.c.ask(*self.query, True),
                       lambda: self.c.infer(lab.parent(), 'wrong', None, frame('pilot'))):
            with self.assertRaises(ValueError):
                action()

    def test_manifest(self):
        raw = self.c.pack()
        self.assertEqual(load(raw), self.c)
        with self.assertRaises(ValueError):
            Council.unpack(raw, sha256(self.c.remove('werk').pack()).hexdigest())
        for data in (raw+b' ', b'{"active":[],'+raw[1:], raw.replace(b'vw-eh-1', b'vw-eh-2'),
                     raw.replace(b'vw-el-1', b'vw-el-2'), b'{}', b'[]'):
            with self.assertRaises(ValueError):
                load(data)
        for field, value in [('active', ['werk', 'werk']), ('active', ['other']),
                             ('school', []), ('extra', 1)]:
            obj = json.loads(raw)
            obj[field] = value
            with self.assertRaises(ValueError):
                load(json.dumps(obj, sort_keys=True, separators=(',', ':')).encode())

    def test_complete_replay_and_unsolved_reserves(self):
        data = lab.study()
        for name, expected in {
                'full': (144, 0, 0, 0, 216), 'empty': (0, 0, 144, 0, 0),
                'absent': (96, 0, 48, 0, 144), 'swapped': (48, 48, 48, 48, 216),
                'damaged': (80, 16, 48, 16, 216), 'repaired': (144, 0, 0, 0, 216)}.items():
            row = data['arms'][name]
            self.assertEqual(tuple(row[k] for k in ('right', 'wrong', 'missing', 'unsupported', 'calls')),
                             expected)
        self.assertEqual(data['delayed'], dict(queued=180, replay_calls=108,
                                               recovered=24, stale_nonempty=16))
        self.assertEqual(data['restarted']['score'], data['arms']['clean'])
        for name, correct, unsupported, possible in [('eh2', 144, 96, 960), ('eh3', 0, 192, 1152)]:
            rows = data['historical'][name]
            self.assertEqual((rows['full']['right'], rows['full']['unsupported']), (correct, unsupported))
            self.assertEqual(rows['oracle_full']['right'], possible)
            self.assertEqual(rows['oracle_full']['unsupported'], 0)
            self.assertEqual(rows['oracle_absent']['right'], possible//2)
            self.assertEqual(rows['oracle_swapped']['right'], 0)
            self.assertEqual(rows['empty']['calls'], 0)
