"""Independent DB contracts. Use axis vectors and a counted, deterministic trunk."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

from vibeweights.environment import Environment, Limits, Signal
from vibeweights.reader11db import ContextExpert, Reader


ORIGIN = sha256(b'synthetic-trunk').hexdigest()
OTHER = sha256(b'second-trunk').hexdigest()
X = np.eye(2, 4096, dtype=np.float32)
TEXT = Signal('lab', 'db.text', tuple(b'First word'))
ASK = Signal('lab', 'db.ask.answer', (1,))
ALSO = Signal('lab', 'db.ask.other', (1,))
OUT = Signal('lab', 'db.out.answer', (0,))
SECOND = Signal('lab', 'db.out.other', (1,))


def _head(name='answer', labels=(0, 1), origin=ORIGIN):
    return Reader.fit(name, origin, X.copy(), list(labels))


class Trunk:
    origin = ORIGIN

    def __init__(self):
        self.calls = []
        self.rows = {'First word': X[0], 'Second': X[1], 'Equal': X[0] + X[1]}

    def encode(self, text):
        self.calls.append(text)
        return self.rows[text].copy()


class ReaderContract(unittest.TestCase):
    def test_sixteen_classes_not_row_indices_or_first_half_only(self):
        x = np.eye(16, 4096, k=4080, dtype=np.float64)
        labels = [(7*i+3) % 16 for i in range(16)]
        reader = Reader.fit('answer', ORIGIN, x, labels)
        raw = reader.pack()
        x.fill(0.)
        labels[:] = [0]*16
        self.assertEqual(raw, reader.pack())
        for i, vector in enumerate(np.eye(16, 4096, k=4080, dtype=np.float32)):
            actual = reader.predict(vector)
            self.assertIs(type(actual), int)
            self.assertEqual(actual, (7*i+3) % 16)

    def test_pinned_round_trip_and_metadata_binding(self):
        reader = _head()
        raw = reader.pack()
        self.assertIs(type(raw), bytes)
        pin = sha256(raw).hexdigest()
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/'reader.db'
            path.write_bytes(raw)
            held = Reader.load(path, pin)
            self.assertEqual(held.pack(), raw)
            self.assertEqual((held.name, held.origin), ('answer', ORIGIN))
            self.assertIsNone(held.predict(X[0] + X[1]))
            for replacement in (_head('other').pack(), _head(origin=OTHER).pack(),
                                raw[:-1] + bytes([raw[-1] ^ 1])):
                path.write_bytes(replacement)
                with self.assertRaises(ValueError):
                    Reader.load(path, pin)
            for malformed in (b'', raw[:-1], raw + b'!', raw + raw):
                path.write_bytes(malformed)
                with self.assertRaises(ValueError):
                    Reader.load(path, sha256(malformed).hexdigest())
            path.unlink()
            self.assertEqual(held.predict(X[0]), 0)

    def test_fit_rejects_bad_identity_classes_and_dimensions(self):
        for origin in (ORIGIN.upper(), '0'*63, '0'*65, 'g'*64, ' '*64):
            with self.subTest(origin=origin), self.assertRaises(ValueError):
                _head(origin=origin)
        for name in ('', 'bad name', 'a/b', 'a'*129):
            with self.subTest(name=name), self.assertRaises(ValueError):
                _head(name)
        for labels in ([0], [0, 0], [1, 2], [0, 2], [-1, 0], [False, True], [0, True], [False, 1],
                       [0, 1.5], [0, 1, 2]):
            with self.subTest(labels=labels), self.assertRaises(ValueError):
                _head(labels=labels)
        with self.assertRaises(ValueError):
            Reader.fit('answer', ORIGIN, np.eye(17, 4096), list(range(17)))
        for x in (X[:, :-1], X[0], X[:, None, :], X.astype(complex), X.astype(bool)):
            with self.subTest(dtype=x.dtype, shape=x.shape), self.assertRaises(ValueError):
                Reader.fit('answer', ORIGIN, x, [0, 1])

    def test_ridge_matches_three_dimensional_primal_and_rescaling(self):
        # Independent primal solve on a subspace with unbalanced class frequencies.
        samples = np.array([[1., 0., 0.], [0., 1., 0.], [0., 0., 1.], [.6, .8, 0.]])
        targets = np.eye(3)[[1, 0, 2, 1]]
        center = samples.mean(axis=0)
        design = samples - center
        w = np.linalg.solve(design.T @ design + .01*np.eye(3), design.T @ targets)
        x = np.zeros((4, 4096))
        x[:, [0, 2048, 4095]] = samples
        reader = Reader.fit('answer', ORIGIN, x, [1, 0, 2, 1])
        np.testing.assert_allclose(reader.weights[[0, 2048, 4095]], w, atol=1e-12, rtol=0.)
        np.testing.assert_allclose(reader.weights[-1], -center @ w, atol=1e-12, rtol=0.)
        for scale in (1., 1e-200, 1e200):
            with self.subTest(scale=scale):
                self.assertEqual(reader.predict(x[0]*scale), 1)
                other = Reader.fit('answer', ORIGIN, x*scale, [1, 0, 2, 1])
                self.assertEqual(other.predict(x[2]), 2)

    def test_pinned_malformed_metadata_and_payload(self):
        raw = _head().pack()
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/'reader.db'
            for malformed in (raw.replace(ORIGIN.encode(), ORIGIN.upper().encode()),
                              raw.replace(b'answer', b'bad id'), raw.replace(b'11db-1', b'11db-9'),
                              raw[:-8] + np.array([np.nan], dtype='<f8').tobytes()):
                self.assertNotEqual(raw, malformed)
                path.write_bytes(malformed)
                with self.assertRaises(ValueError):
                    Reader.load(path, sha256(malformed).hexdigest())

    def test_bad_values_cannot_become_class_zero_or_silent_abstention(self):
        reader = _head()
        for bad in (X, X[0, :-1], X[0].astype(complex), X[0].astype(bool)):
            with self.assertRaises(ValueError):
                reader.predict(bad)
        for value in (np.nan, np.inf, -np.inf):
            bad = X.copy()
            bad[0, -1] = value
            with self.assertRaises(ValueError):
                Reader.fit('answer', ORIGIN, bad, [0, 1])
            with self.assertRaises(ValueError):
                reader.predict(bad[0])


class ServiceContract(unittest.TestCase):
    def setUp(self):
        self.trunk = Trunk()
        self.heads = [_head(), _head('other', (1, 0))]
        self.service = ContextExpert('reader', 'lab', self.trunk, self.heads)

    def test_registration_requires_unique_names_and_common_origin(self):
        for heads in ([self.heads[0], _head()], [self.heads[0], _head('other', origin=OTHER)]):
            with self.assertRaises(ValueError):
                ContextExpert('reader', 'lab', self.trunk, heads)
        self.assertEqual(self.trunk.calls, [])

    def test_origin_drift_fails_before_encoding(self):
        self.trunk.origin = OTHER
        with self.assertRaises(ValueError):
            self.service.forward((TEXT, ASK))
        self.assertEqual(self.trunk.calls, [])

    def test_counted_native_trunk_pooling_and_budget(self):
        from vibeweights.reader11db import Trunk
        with patch('vibeweights.reader11db.Front') as front:
            trunk = Trunk('.', ORIGIN, OTHER)
            encoder = front.return_value
            states = np.arange(3*2048, dtype=float).reshape(1, 3, 2048)
            encoder.tokenize.return_value = [5, 6, 7]
            encoder.start.return_value = np.zeros((3, 2048))
            encoder.block.return_value = (None, states)
            encoder.read.return_value = states
            np.testing.assert_array_equal(trunk.encode('First word'),
                                          np.concatenate((states[0, 1], states[0, 2])))
            encoder.read.assert_called_once_with(states)
            encoder.tokenize.return_value = list(range(129))
            with self.assertRaises(ValueError):
                trunk.encode('Second')
            self.assertEqual(encoder.start.call_count, 1)
            self.assertEqual((trunk.calls, trunk.positions), (1, 3))
            self.assertNotEqual(Trunk('.', OTHER, ORIGIN).origin, trunk.origin)

    def test_one_encoding_per_snapshot_no_cross_request_state(self):
        self.assertEqual(self.service.id, 'reader')
        snapshot = (ALSO, TEXT, ASK)
        self.assertTrue(self.service.relevant(snapshot))
        self.assertEqual(self.trunk.calls, [])
        out = self.service.forward(snapshot)
        self.assertIs(type(out), tuple)
        self.assertCountEqual(out, [OUT, SECOND])
        self.assertEqual(self.trunk.calls, ['First word'])
        self.assertEqual(self.service.forward((TEXT, ASK, OUT, ALSO)), (SECOND,))
        self.assertEqual(self.service.forward((Signal('lab', 'db.text', tuple(b'Second')), ASK)),
                         (Signal('lab', 'db.out.answer', (1,)),))
        self.assertEqual(self.service.forward((Signal('lab', 'db.text', tuple(b'Equal')), ASK)), ())
        self.assertEqual(self.service.forward((TEXT, ASK)), (OUT,))
        self.assertEqual(self.trunk.calls, ['First word', 'First word', 'Second', 'Equal', 'First word'])

    def test_inactive_path_is_inert_even_for_forced_environment_probe(self):
        world = Signal('elsewhere', TEXT.topic, TEXT.values)
        ask = Signal('elsewhere', ASK.topic, ASK.values)
        off = Signal('lab', ASK.topic, (0,))
        for snapshot in ((), (TEXT,), (ASK,), (world, ASK), (TEXT, ask), (world, ask),
                         (TEXT, off), (TEXT, ASK, OUT), (TEXT, Signal('lab', 'db.ask.unknown', (1,)))):
            with self.subTest(snapshot=snapshot):
                self.assertFalse(self.service.relevant(snapshot))
                self.assertEqual(self.service.forward(snapshot), ())
        env = Environment([self.service], {})
        result = env.run([TEXT, off], ('lab', OUT.topic), limits=Limits(probes=1))
        self.assertEqual((result['probes'], result['steps'], result['faults']), (1, 0, []))
        self.assertEqual(self.trunk.calls, [])
        self.assertEqual(self.service.forward((TEXT, ASK, Signal('elsewhere', OUT.topic, (0,)))), (OUT,))

    def test_invalid_ascii_and_bad_trunk_output(self):
        for codes in ((-1,), (128,), (65.5,), (65, 256)):
            with self.subTest(codes=codes), self.assertRaises(ValueError):
                self.service.forward((Signal('lab', 'db.text', codes), ASK))
        self.assertEqual(self.trunk.calls, [])
        for bad in (X, X[0, :-1], np.full(4096, np.nan)):
            self.trunk.rows['First word'] = bad
            with self.assertRaises(ValueError):
                self.service.forward((TEXT, ASK, ALSO))

    def test_environment_validator_has_last_word(self):
        goal = ('lab', OUT.topic)
        checked = []

        def reject(snapshot, values):
            checked.append(values)
            return False

        rejected = Environment([self.service], {goal: reject}).run([TEXT, ASK], goal)
        self.assertEqual(checked, [(0,)])
        self.assertEqual(rejected['status'], 'STAGNATION')
        self.assertIsNone(rejected['value'])
        self.assertEqual(rejected['faults'], [])
        self.assertNotIn(OUT.topic, [f['topic'] for f in rejected['facts']])
        self.assertEqual(rejected['hypotheses'], [dict(scope='lab', topic=OUT.topic,
                                                       source='reader', values=(0,))])
        accepted = Environment([self.service], {goal: lambda snapshot, v: v == (0,),
                               ('lab', SECOND.topic): lambda snapshot, v: v == (1,)}).run(
                                   [TEXT, ASK, ALSO], goal)
        self.assertEqual((accepted['status'], accepted['value'], accepted['faults']), ('OK', [0], []))
        self.assertEqual(accepted['steps'], 1)
        self.assertIn(SECOND.topic, [f['topic'] for f in accepted['facts']])
        self.assertEqual(self.trunk.calls, ['First word', 'First word'])
