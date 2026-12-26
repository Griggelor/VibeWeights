import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import numpy as np
from vibeweights.protect11bo import protect
from vibeweights.capsule11bo import export_head
from vibeweights.population11bn import Population
from vibeweights.expert11bn import Specialist
from vibeweights.sensor11bm import Sensor, assimilate, unpack


class Recipient(unittest.TestCase):
    def setUp(self):
        base = unpack(assimilate((np.zeros((480,80)), np.zeros(80),
                                  np.zeros((80,10)), np.eye(10)[0])))
        def expert(label, axis):
            model = Sensor((*base.weights[:3], np.eye(10,dtype=np.float32)[label]))
            g = np.zeros(481,dtype=np.float32)
            g[axis] = 1.
            return Specialist(base,model,g)
        self.receiver = Population(base)
        self.receiver.add(expert(1,0))
        source = Population(base)
        self.key = source.add(expert(2,1))
        self.raw = export_head(source,self.key)
        self.x = np.zeros((4,480))
        self.x[:,:2] = [[2.,3.],[0.,.1],[2.,3.1],[0.,1.1]]

    def test_existing_specialist_has_precedence_at_tie(self):
        before = self.receiver.encode()
        guarded, key, n, shift = protect(self.receiver,self.raw,self.x[:2])
        self.assertEqual(n,2)
        self.assertGreater(shift,1.)
        self.assertLess(shift,1.00001)
        self.assertNotEqual(key,self.key)
        self.assertEqual(guarded.predict(self.x)[0].argmax(1).tolist(),[1,0,2,2])
        guarded.forget(key)
        self.assertEqual(before,guarded.encode())
        self.assertEqual(before,self.receiver.encode())

    def test_no_conflict_and_rejected_material(self):
        _, key, n, shift = protect(self.receiver,self.raw,-self.x)
        self.assertEqual((key,n,shift),(self.key,0,0.))
        for bad in (self.x[:0], self.x[:,:479], self.x*float('nan'), ['x']):
            with self.assertRaises(ValueError):
                protect(self.receiver,self.raw,bad)

    def test_cli_protection_and_invalid_array(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            script = Path(__file__).resolve().parents[1]/'scripts/capsule11bo.py'
            (root/'recv').write_bytes(self.receiver.encode())
            (root/'head').write_bytes(self.raw)
            def run():
                return subprocess.run([sys.executable,script,'import',root/'recv',root/'head',
                                       '--out',root/'out','--reserve',root/'x.npy'],
                                      capture_output=True, timeout=15)
            np.save(root/'x.npy',self.x[:2])
            with (root/'x.npy').open('ab') as out:
                out.write(b'junk')
            self.assertNotEqual(run().returncode,0)
            self.assertFalse((root/'out').exists())
            np.save(root/'x.npy',self.x[:2])
            result = run()
            self.assertEqual(result.returncode,0,result.stderr)
            info = json.loads(result.stdout)
            self.assertEqual((info['reserve_changes_before'],info['reserve_changes_after']),(2,0))
            p = Population.decode((root/'out').read_bytes())
            self.assertEqual(p.predict(self.x)[0].argmax(1).tolist(),[1,0,2,2])
