"""Exercise the handoff from unknown rule orientation to revised, portable weights."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import transfer11cm as demo
from vibeweights import core11cg as cg


class Transfer(unittest.TestCase):
    def test_cli_and_detached_weights(self):
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work)/'weights'
            command = [sys.executable, str(ROOT/'scripts/transfer11cm.py'), '--out', str(folder)]
            subprocess.run(command, check=True, capture_output=True, timeout=30)
            results = json.loads((folder/'report.json').read_bytes())
            source = results['source']
            base = (folder/'initial.cg').read_bytes()
            new = (folder/'revised.cg').read_bytes()
            self.assertEqual(sha256(base).hexdigest(), results['base'])
            self.assertEqual(sha256(new).hexdigest(), results['revised'])
            p, k = cg.load(base, source)
            q, other = cg.load(new, source)
            self.assertEqual(cg.weights(k, cg.CORE), cg.weights(other, cg.CORE))
            x, switches = cg.recall(p)
            after, changed = cg.recall(q)
            self.assertEqual(np.flatnonzero(switches != changed).tolist(), [1,3,11,18,19,26,31])
            np.testing.assert_array_equal(x, after)
            # Orientation zero is the independent physical alphabet.
            state = after.copy()
            paths = np.arange(32*51).reshape(32, 51) % 32
            actual = cg.predict(new, source, np.arange(32), paths)
            for column, ids in enumerate(paths.T):
                state = np.where(changed[ids], np.array([1,0,2,3])[state], (state+1)%4)
                np.testing.assert_array_equal(state, actual[:, column])
            second = subprocess.run(command, capture_output=True, timeout=30)
            self.assertNotEqual(second.returncode, 0)
            self.assertEqual(new, (folder/'revised.cg').read_bytes())

    def test_wrong_rule_never_exports_a_proposal(self):
        source, kernel, _ = demo.cj.inputs()
        with self.assertRaisesRegex(ValueError, 'transfer declined'):
            demo.adopt(None, kernel, source, demo.lab.EXAMPLE, lambda start, ops: start)

    def test_opposite_codes_still_support_independent_confirmation(self):
        report, base, new = demo.demo(47)
        self.assertNotEqual(base, new)
        self.assertEqual(report['revised_exact'], 128)
        self.assertTrue(report['rollback'])
        self.assertEqual(report['hypothesis_calls'], 32)
        self.assertLessEqual(len(report['observations']), 8)
