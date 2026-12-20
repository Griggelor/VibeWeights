"""Offline end-to-end checks for the PT02 evidence and the scientific stop."""
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from pathlib import Path
import json
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from check_scope_pt02 import verify, DIRECTORY, review
from scope_pt02 import prepare
from pt02_data import build, encode
import trial_pt02


class TestArchive(unittest.TestCase):
    def test_scientific_stops(self):
        with redirect_stdout(StringIO()), patch.object(trial_pt02,"worker") as worker:
            self.assertEqual(trial_pt02.run(None),"STOP_PREFLIGHT")
            worker.assert_not_called()
            self.assertFalse(verify())

    def test_recomputed_receipt_cannot_hide_modified_prompt(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp)
            sets=d/"scope"
            prepare(sets)
            original=d/"original"
            original.mkdir()
            for k,v in build().items():
                (original/(k+".json")).write_bytes(encode(v))
            folder=DIRECTORY/"confirm_pt02-chest"
            raw=json.loads((folder/"report.json").read_bytes())
            raw["rows"][0]["messages"][-1]["content"]+=" altered"
            data=encode(raw)
            (d/"report.json").write_bytes(data)
            (d/"cold.json").write_bytes(encode(dict(status="COLD_EXACT",
                report_sha256=sha256(data).hexdigest(),native_calls=raw["native_calls"])))
            with redirect_stdout(StringIO()),self.assertRaisesRegex(ValueError,"input"):
                review(d,sets,original,"chest")
