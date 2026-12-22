import tempfile
import unittest
from pathlib import Path

from vibeweights.evidence11ag import EvidenceLedger, LedgerError


class EvidenceLedgerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / 'evidence.jsonl'

    def tearDown(self):
        self.temp.cleanup()

    def add(self, ledger, content=b'image', **kwargs):
        return ledger.add_observation('Quelle A', 'interne Lehrnutzung', content,
                                      crop='x=1,y=2,w=3,h=4', interval=(0, 2),
                                      preprocessing='RGB', encoder='v1', **kwargs)

    def test_round_trip_separates_claim_and_hypothesis(self):
        ledger = EvidenceLedger(self.path)
        obs = self.add(ledger, source_family='familie', scene='szene')
        claim = ledger.add_claim(obs, 'Im Bild ist ein roter Kreis.')
        hypothesis = ledger.add_hypothesis([claim], 'Der Kreis könnte ein Signal sein.')
        reopened = EvidenceLedger(self.path)
        self.assertTrue(reopened.verify())
        self.assertEqual([x['id'] for x in reopened.active_records()], [obs, claim, hypothesis])
        self.assertEqual(reopened.active_records(record_id=obs)[0]['sha256'],
                         reopened.active_records(kind='observation')[0]['sha256'])
        self.assertEqual(reopened.active_records(content_sha256='nope'), [])

    def test_same_file_and_related_scene_cannot_cross_split(self):
        ledger = EvidenceLedger(self.path)
        self.add(ledger, content=b'same', split='train')
        with self.assertRaises(LedgerError):
            self.add(ledger, content=b'same', split='eval')
        self.add(ledger, content=b'other', scene='shared', split='eval')
        with self.assertRaises(LedgerError):
            self.add(ledger, content=b'bridge', source_family='new', scene='shared', split='train')

    def test_unspecified_record_cannot_bridge_groups_retroactively(self):
        ledger = EvidenceLedger(self.path)
        self.add(ledger, content=b'a', source_family='left', split='train')
        self.add(ledger, content=b'b', scene='right', split='eval')
        with self.assertRaises(LedgerError):
            self.add(ledger, content=b'bridge', source_family='left', scene='right', split='unspecified')

    def test_revoke_cascades_without_removing_journal_history(self):
        ledger = EvidenceLedger(self.path)
        obs = self.add(ledger)
        claim = ledger.add_claim(obs, 'Beobachtung')
        hypothesis = ledger.add_hypothesis([claim], 'Vermutung')
        ledger.revoke(obs, 'Quelle zurückgezogen')
        prior_size = self.path.stat().st_size
        with self.assertRaises(LedgerError):
            ledger.revoke(obs, 'Doppelter Widerruf')
        self.assertEqual(self.path.stat().st_size, prior_size)
        self.assertEqual(ledger.active_records(), [])
        reopened = EvidenceLedger(self.path)
        self.assertEqual(reopened.active_records(), [])
        self.assertEqual(len(reopened.records), 3)

    def test_tampering_is_detected_after_restart(self):
        ledger = EvidenceLedger(self.path)
        obs = self.add(ledger)
        ledger.add_claim(obs, 'Aussage')
        lines = self.path.read_text(encoding='utf-8').splitlines()
        lines[0] = lines[0].replace('Quelle A', 'Quelle B')
        self.path.write_text('\n'.join(lines) + '\n', encoding='utf-8')
        with self.assertRaises(LedgerError):
            EvidenceLedger(self.path)


if __name__ == '__main__':
    unittest.main()
