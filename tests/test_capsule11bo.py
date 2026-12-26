from hashlib import sha256
from pathlib import Path
import os
import subprocess
import sys
import tempfile
import unittest

import numpy as np

from vibeweights.capsule11bo import export_head, import_head
from vibeweights.expert11bn import Specialist
from vibeweights.population11bn import Population
from vibeweights.sensor11bm import Sensor, assimilate, unpack


class Capsule(unittest.TestCase):
    def setUp(self):
        self.base = unpack(assimilate((np.zeros((480, 80)), np.zeros(80),
                                       np.zeros((80, 10)), np.eye(10)[0])))
        expert = Sensor((*self.base.weights[:3], np.eye(10, dtype=np.float32)[3]))
        gate = np.zeros(481, dtype=np.float32)
        gate[0], gate[-1] = 1, -.25
        self.sender = Population(self.base)
        self.receiver = Population(self.base)
        self.key = self.sender.add(Specialist(self.base, expert, gate))
        self.data = export_head(self.sender, self.key)

    def test_lossless_detached_head_and_undo(self):
        self.assertEqual(len(self.data), 5232)
        before = self.receiver.encode()
        joined, key = import_head(self.receiver, self.data)
        self.assertEqual(key, self.key)
        self.assertEqual(joined.encode(), self.sender.encode())
        self.assertEqual(self.receiver.encode(), before)
        x = np.zeros((2, 480))
        x[:, 0] = [.25, .26]
        self.assertEqual(joined.predict(x)[0].argmax(1).tolist(), [0, 3])
        joined.forget(key)
        self.assertEqual(joined.encode(), before)

    def test_different_readout_alone_and_duplicate(self):
        foreign = Population(Sensor((*self.base.weights[:3], np.eye(10, dtype=np.float32)[2])))
        for model in (foreign, self.sender):
            before = model.encode()
            with self.assertRaises(ValueError):
                import_head(model, self.data)
            self.assertEqual(model.encode(), before)
        with self.assertRaises(ValueError):
            export_head(self.receiver, self.key)

    def test_corruption_and_rechecksummed_nonfinite_fields(self):
        before = self.receiver.encode()
        bad = [self.data[:-1], self.data+b"x", self.data[:-2]+b"xx", bytearray(self.data)]
        for offset, value in ((0, b"FAIL"), (36, np.nan), (36+800*4, np.inf),
                              (36+810*4, -np.inf), (36+1290*4, np.nan)):
            body = bytearray(self.data[:-32])
            body[offset:offset+4] = value if not offset else np.array(value, dtype="<f4").tobytes()
            bad.append(bytes(body) + sha256(body).digest())
        for data in bad:
            with self.assertRaises(ValueError):
                import_head(self.receiver, data)
            self.assertEqual(self.receiver.encode(), before)

    def test_cli_no_overwrite_or_partial_output(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as td:
            def cli(*args):
                return subprocess.run([sys.executable, root/"scripts/capsule11bo.py", *args],
                                      cwd=td, capture_output=True, timeout=30,
                                      env=dict(os.environ, PYTHONPATH=str(root/"src"))).returncode
            source, target = Path(td)/"source.vwp", Path(td)/"target.vwp"
            source.write_bytes(self.sender.encode())
            target.write_bytes(self.receiver.encode())
            self.assertEqual(cli("export", source, self.key, "--out", "head"), 0)
            self.assertNotEqual(cli("import", target, "head", "--out", source), 0)
            self.assertNotEqual(cli("import", source, "head", "--out", "new.vwp"), 0)
            self.assertFalse((Path(td)/"new.vwp").exists())
            self.assertEqual(cli("import", target, "head", "--out", "new.vwp"), 0)
            self.assertEqual((Path(td)/"new.vwp").read_bytes(), self.sender.encode())
            self.assertEqual(source.read_bytes(), self.sender.encode())
            self.assertEqual(target.read_bytes(), self.receiver.encode())
