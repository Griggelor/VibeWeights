import sys
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch
from hashlib import sha256

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import transfer03 as t
from scope_pt02 import prepare,load
from pt02_data import encode,FAMILIES


class TrialSafety(unittest.TestCase):
    def test_confirmed_training_inputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            ds=Path(tmp)/"inputs"
            prepare(ds)
            rows=t.lessons(ds)
            self.assertEqual(len(rows),22)
            self.assertEqual(sha256(encode(rows)).hexdigest(),
                             "25749b11b87e1f2a6b2d80a778ce400a01613b58f58a1639eba73edaa987b6c0")
            controls={q["question"] for f in FAMILIES for q in load(ds,f+"-practice-questions")
                      if not q["pair"]}
            self.assertFalse(controls.intersection(r["question"] for r in rows))
            for i in range(0,16,2):
                a,b=rows[i:i+2]
                self.assertEqual(a["answer"],b["other"])
                self.assertEqual(a["other"],b["answer"])
                self.assertEqual(a["key"].split("-")[0],b["key"].split("-")[0])

    def test_preflight_cannot_be_skipped(self):
        with patch.object(t,"verify",return_value=False),patch.object(t,"worker") as work:
            for operation in ("replica","train","proceed"):
                with self.assertRaisesRegex(ValueError,"PT03 must pass"):
                    t.main(operation)
            work.assert_not_called()

    def test_baseline_and_practice_stops(self):
        bad={f:{"blind":{"pairs":4,"controls":4},"gate":{"passed":False}} for f in FAMILIES}
        with patch.object(t,"merge_replica",return_value=bad),patch.object(t,"bind") as bind:
            self.assertEqual(t.train(None),"STOP_BASELINE")
            self.assertEqual(t.proceed(None),"STOP_PRACTICE")
            bind.assert_not_called()

    def test_mismatched_replay(self):
        with tempfile.TemporaryDirectory() as tmp,patch.object(t,"INBOX",Path(tmp)):
            for mode in ("a","b"):
                folder=Path(tmp)/("parent-"+mode)
                folder.mkdir()
                (folder/"practice-parent.json").write_text(mode)
            with self.assertRaisesRegex(ValueError,"runner mismatch"):
                t.merge_replica(None,"parent")
