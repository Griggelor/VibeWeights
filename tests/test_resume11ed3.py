"""Restart trust boundary, teacher accounting and deterministic continuation."""
from hashlib import sha256
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import choice11ed as ed
import resume11ed3 as lab
from vibeweights.resume11ed3 import LIMIT, Restartable


def digest(raw):
    return sha256(raw).hexdigest()


class RestartTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = ed.du.material()
        offers = tuple(f.tokens for f, _, _ in data)
        school = ed.ActionSchool(offers)
        log, actual = ed.teach_run(data, school, offers, 0, 'value', True)
        i = tuple(log)[6]
        cls.args = offers, 'value', log, i, actual[i]
        cls.clean, _ = ed.teach_run(data, school, offers, 0, 'value', False)
        cls.reference = ed.fit(data, cls.clean).pack()
        repair = Restartable(*cls.args)
        repair.advance(2, cls.clean.__getitem__)
        cls.raw = repair.snapshot()

    def test_resume_twice_and_completed(self):
        repair = Restartable.restore(self.raw, digest(self.raw), *self.args)
        calls = []

        def teach(i):
            calls.append(i)
            return self.clean[i]

        self.assertEqual(repair.used, 2)
        self.assertIsNone(repair.advance(0, self.fail))
        self.assertIsNone(repair.advance(1, teach))
        raw = repair.snapshot()
        repair = Restartable.restore(raw, digest(raw), *self.args)
        head = repair.advance(8, teach)
        self.assertEqual(head.pack(), self.reference)
        self.assertEqual(calls, [i for i in self.clean if i not in self.args[2]][2:])
        self.assertEqual(repair.used, 2 + len(calls))
        raw = repair.snapshot()
        restored = Restartable.restore(raw, digest(raw), *self.args)
        self.assertEqual(restored.advance(0, self.fail).pack(), self.reference)

    def test_context_binding_including_the_original_bad_answer(self):
        offers, p, log, i, y = self.args
        variants = [(offers[::-1], p, log, i, y), (offers, 'expected', log, i, y),
                    (offers, p, dict(reversed(log.items())), i, y),
                    (offers, p, {**log, i: y}, i, y), (offers, p, log, i, (y+1) % 6)]
        for args in variants:
            with self.assertRaises(ValueError):
                Restartable.restore(self.raw, digest(self.raw), *args)
        with self.assertRaises(ValueError):
            Restartable.restore(self.raw, digest(self.raw), *self.args, margin=.35)

    def test_reject_untrusted_or_noncanonical_encoding(self):
        for raw in [b'', b'x'*(LIMIT+1), b'['*2000, b'\xff', self.raw+b' ',
                    self.raw.replace(b'{', b'{"used":2,', 1), b'null', b'[]']:
            with self.assertRaises(ValueError):
                Restartable.restore(raw, digest(raw), *self.args)
        with self.assertRaises(ValueError):
            Restartable.restore(bytearray(self.raw), digest(self.raw), *self.args)
        with self.assertRaises(ValueError):
            Restartable.restore(self.raw, '0'*64, *self.args)

    def test_reject_impossible_transcripts_even_with_matching_digest(self):
        state = json.loads(self.raw)
        saved = state['extra']
        for field, value in [('pending', None), ('used', True), ('used', 1),
                             ('path', state['path'][::-1]), ('extra', saved[::-1]),
                             ('extra', [saved[0], saved[0]]), ('extra', [[True, 1]]),
                             ('extra', [[saved[0][0], False]]), ('extra', [[saved[0][0], 6]]),
                             ('unknown', 0)]:
            raw = json.dumps({**state, field: value}, sort_keys=True, separators=(',', ':')).encode()
            with self.assertRaises(ValueError):
                Restartable.restore(raw, digest(raw), *self.args)

    def test_failed_or_inflight_attempt_cannot_be_forgotten(self):
        repair = Restartable(*self.args)
        with self.assertRaises(ValueError):
            repair.snapshot()

        def unavailable(i):
            with self.assertRaises(ValueError):
                repair.snapshot()
            raise TimeoutError

        with self.assertRaises(TimeoutError):
            repair.advance(1, unavailable)
        with self.assertRaises(ValueError):
            repair.advance(1, lambda _: None)
        repair.advance(1, self.clean.__getitem__)
        self.assertEqual(repair.used, 3)
        with self.assertRaises(ValueError):
            repair.snapshot()

    def test_untrusted_archive_rejected_before_restart(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/'archive'
            for raw in (b'[]', b'a'*(lab.LIMIT+1)):
                path.write_bytes(raw)
                with self.assertRaises(ValueError):
                    lab.study(path)
