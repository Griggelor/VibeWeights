import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from replay11bp import compare


class Replay(unittest.TestCase):
    def test_quality_differences_are_not_timing_noise(self):
        with TemporaryDirectory() as folder:
            candidate = Path(folder)/'lineage.json'
            reference = Path(folder)/'reference.json'
            row = dict(passed=False, seconds=17, distances={'6': dict(
                criteria=dict(cpu=True, sides=False, target=True), lost=42)})
            reference.write_text(json.dumps(row))
            row['seconds'] = 35
            row['distances']['6']['criteria']['cpu'] = False
            candidate.write_text(json.dumps(row))
            compare(candidate, reference)
            row['distances']['6']['lost'] = 43
            candidate.write_text(json.dumps(row))
            with self.assertRaises(ValueError):
                compare(candidate, reference)
