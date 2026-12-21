from dataclasses import replace
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
try:
    import trial_bridge10 as bridge
finally:
    sys.path.pop(0)


class BridgeTest(unittest.TestCase):
    def test_withdrawal_during_probes(self):
        result = bridge.run()
        self.assertEqual(result["projected_labels"], 48)
        self.assertEqual(result["units"], 120)
        self.assertEqual(result["accepted"], 1)
        self.assertEqual(result["after_withdrawal"], 0)
        self.assertEqual(result["spent_after_withdrawal"], 0)

    def test_labels_from_live_source_and_expiry(self):
        with tempfile.TemporaryDirectory() as tmp, bridge.KnowledgeLedger(Path(tmp)/"facts") as ledger:
            book = bridge.RevisionBook(ledger, "school")
            p = bridge.proposal(101, 0, "parent", "progress", "pending")
            ids = bridge.publish(book, p)
            archive = bridge.compact_evidence(book, tick=1)
            b = p.menu[0]
            inverted = replace(b, rows=tuple((x, 1-y) for x,y in b.rows))
            wrong = replace(p, menu=(inverted,)+p.menu[1:])
            actual = bridge.materialize(book, archive, ids, wrong, 1)
            self.assertEqual(actual.menu, p.menu)
            self.assertEqual(actual.probes, p.probes)
            for bad in (ids[:-1], ids[::-1]):
                with self.assertRaisesRegex(ValueError, "incomplete"):
                    bridge.source(book, archive, bad, 1)
            with self.assertRaisesRegex(ValueError, "stale"):
                bridge.materialize(book, archive, ids, p, 5)
