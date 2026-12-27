"""Equal-cost checks, withheld resolutions, untouched parent and blind transfer."""
from hashlib import sha256
from pathlib import Path
import string
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'scripts'))
import review11cw as lab


def protected():
    # A dummy alphabet, all within-word substrings and artificial scores.
    # No model data. Full word tokens allow independent expected edit counts.
    pairs = (lab.examples(0) | lab.examples(2) | lab.labels(lab.cv.FRESH)
             | lab.labels(lab.UNSEEN))
    tokens = set(' '+string.ascii_letters)
    for _, word in pairs:
        tokens.update(word[i:j] for i in range(len(word)) for j in range(i+1, len(word)+1))
    ranks = sorted(tokens, key=lambda x: (len(x), x))
    names = list(lab.cs.WORDS)
    table = np.zeros((len(tokens), 4), dtype='<f4')
    for (topic, word), v in pairs.items():
        table[ranks.index(word), names.index(topic)] = -.1*v if word in ('frosty', 'nippy') else v
    return lab.LexicalHeads(names, ranks, table)


class Review(unittest.TestCase):
    def test_blind_budget(self):
        model = protected()
        keys = sorted(lab.labels(lab.UNSEEN))
        chosen = lab.questions(model, keys, 2)
        self.assertEqual(chosen, lab.questions(model, reversed(keys), 2))
        self.assertEqual(len(chosen), 8)
        self.assertEqual([w for t, w in chosen if t == 'temperature'], ['nippy', 'blazing'])
        self.assertEqual(lab.questions(model, keys, 0), ())
        for args in [(keys, True), (keys, -1), (keys*2, 1)]:
            with self.assertRaises(ValueError):
                lab.questions(model, *args)
        with patch.dict(lab.UNSEEN, temperature=lab.cv.FRESH['temperature']):
            with self.assertRaises(ValueError):
                lab.validate()

    def test_exact_random_cost_and_standalone(self):
        model = protected()
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work)
            data = folder/'base.vw'
            data.write_bytes(model.pack())
            pin = sha256(data.read_bytes()).hexdigest()
            report = lab.build(model, folder/'lab')
            self.assertEqual(report['parent'], pin)
            self.assertEqual(model.pack(), data.read_bytes())
            self.assertEqual(report['new']['original'], report['transfer'])
            for row in (report['previous'], report['new']):
                self.assertEqual((row['found'], row['weights_changed']), (1, 1))
                self.assertEqual(row['old_flips']+row['unasked_flips'], 0)
                self.assertTrue(row['beats_random'])
                self.assertEqual(row['abstain']['ties'], 8)
                self.assertEqual(row['exact'], row['revised'])
                self.assertEqual(row['revised']['hits'], 32)
                self.assertEqual(row['random']['found'], .25)
                for k, v in [('hits', 750), ('missed', 18), ('unsupported', 54)]:
                    self.assertEqual(row['random']['reverse'][k], v)
            import json
            (folder/'lab'/'report.json').write_text(json.dumps(report), encoding='utf-8')
            cmd = [sys.executable, str(ROOT/'scripts'/'review11cw.py'), '--model', str(data),
                   '--digest', pin, '--out', str(folder/'lab'), '--replay']
            result = subprocess.run(cmd, check=True, capture_output=True, text=True, timeout=30)
            self.assertEqual(result.stdout.strip().split()[2:], report['outputs'])
            (folder/'lab'/'new.vw').write_bytes(data.read_bytes())
            self.assertNotEqual(subprocess.run(cmd, capture_output=True, timeout=30).returncode, 0)
