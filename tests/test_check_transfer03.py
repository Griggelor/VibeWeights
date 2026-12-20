import json
from pathlib import Path
import shutil
import tempfile
import unittest

import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import check_transfer03 as audit


class ArchiveTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.folder = Path(self.tmp.name) / 'archive'
        shutil.copytree(audit.ARCHIVE, self.folder)

    def test_archived_scores_and_decision(self):
        scores = audit.audit(self.folder)
        self.assertEqual(scores['ce']['kite']['singles'], 4)
        self.assertFalse(any(scores[a][f]['gate']['passed'] for a in ('ce', 'contrast') for f in ('kite', 'chest')))

    def test_report_tampering_is_rejected(self):
        path = self.folder / 'practice-ce.json'
        path.write_bytes(path.read_bytes() + b' ')
        with self.assertRaises(ValueError):
            audit.audit(self.folder)

    def test_forged_score_is_recomputed_even_if_hash_is_replaced(self):
        path = self.folder / 'practice-ce-score.json'
        score = json.loads(path.read_bytes())
        score['kite']['gate']['passed'] = True
        path.write_text(json.dumps(score))
        manifest_path = self.folder / 'manifest.json'
        manifest = json.loads(manifest_path.read_bytes())
        manifest['files'][path.name] = audit.digest(path)
        manifest_path.write_text(json.dumps(manifest))
        with self.assertRaises(ValueError):
            audit.audit(self.folder)

    def test_replica_mismatch_is_rejected(self):
        incoming = Path(self.tmp.name) / 'incoming'
        for arm in audit.ARMS:
            for replica in ('a', 'b'):
                folder = incoming / f'{arm}-{replica}'
                folder.mkdir(parents=True)
                shutil.copy(self.folder / f'practice-{arm}.json', folder)
        (incoming / 'ce-b/practice-ce.json').write_text('{}')
        with self.assertRaises(ValueError):
            audit.audit(self.folder, incoming)


if __name__ == '__main__':
    unittest.main()
