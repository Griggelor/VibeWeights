"""Cross-stage checks independent of the large donor, including pre-declared controls."""
from hashlib import sha256
from pathlib import Path
import string
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import assign11dc as dc
import check11da as da


class Alphabet:
    ranks = {w.encode(): i for i, w in enumerate(string.ascii_lowercase)}

    def embeddings(self, ids):
        return np.eye(26, 2048, dtype='f')[ids]


class Campaign(unittest.TestCase):
    def test_blind_inventory_is_disjoint_across_topics(self):
        da.validate()
        word = next(w for topic, w in da.cw.labels(da.cw.UNSEEN) if topic != 'speed')
        with patch.dict(da.UNSEEN, speed=([word]+da.UNSEEN['speed'][0][1:], da.UNSEEN['speed'][1])):
            with self.assertRaises(ValueError):
                da.validate()

    def test_structured_controls_are_sensitive_to_swapped_assignment(self):
        counts = dc.fit()
        self.assertEqual(int(counts.sum()), 128)
        self.assertEqual(int(counts.any(axis=1).sum()), 16)
        oracle = dc.evaluate(counts, forced=False)
        wrong = dc.evaluate(counts, forced=True)
        self.assertEqual((oracle['pairs'], oracle['correct'], oracle['unsupported']), (24, 1536, 0))
        self.assertEqual((wrong['pairs'], wrong['correct'], wrong['unsupported']), (0, 768, 768))
        self.assertEqual(dc.evaluate(counts, lambda x, y: int(x == y))['abstain'], 1536)
        self.assertEqual(len(dc.inventory()), 96)

    def test_score_only_replay_with_a_tiny_vocab(self):
        raw = dc.b.compress(Alphabet(), dc.fit())
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            file = root/'binding.vw'
            file.write_bytes(raw)
            digest = sha256(raw).hexdigest()
            held = dc.b.Binding.load(file, digest)
            stats = dc.check(held)
            self.assertEqual(stats['correct'] + stats['abstain'] + stats['unsupported'], 1536)
            self.assertEqual(stats['pairs']+len(stats['mismatched'])+len(stats['ties']), 24)
            # A different answer record must not be accepted as a replay.
            other = dict(stats, correct=stats['correct']-1)
            report = dict(sha256=digest, arms=dict(compact=other))
            (root/'report.json').write_text(dc.json.dumps(report), encoding='utf-8')
            with self.assertRaisesRegex(ArithmeticError, 'restart drift'):
                dc.replay(root)
