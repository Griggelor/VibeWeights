from collections import Counter
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from pt02_data import build, manifest, MANIFEST, SPLITS, FAMILIES, load, encode
from pt02_score import tally
from pt02_preflight import messages


class TestPT02(unittest.TestCase):
    def test_material(self):
        data = build()
        self.assertEqual(manifest(data),json.loads(MANIFEST.read_bytes()))
        self.assertEqual(len(set(SPLITS.values())), 6)
        names, prompts = set(), set()
        for f, (worlds, _, signs, values, *_) in FAMILIES.items():
            for stage in SPLITS:
                qs = data[f+"-"+stage+"-questions"]
                goals = data[f+"-"+stage+"-targets"]
                self.assertEqual(len(qs),13)
                for k in {q["pair"] for q in qs if q["pair"]}:
                    self.assertNotIn(k,names)
                    names.add(k)
                    a,b = [x for x in qs if x["pair"] == k]
                    self.assertNotEqual(a["world"],b["world"])
                    self.assertEqual(a["question"].replace(a["world"],b["world"]),b["question"])
                    self.assertEqual({goals[q["key"]]["initial"] for q in (a,b)}, set(values))
                    for q in (a,b):
                        self.assertNotIn(q["question"],prompts)
                        prompts.add(q["question"])
                        sign, = [s for s in signs if s in q["question"]]
                        world = q["world"]
                        # Independently tabulated from the four stated rules.
                        table = {"nalo":{"star":"red","circle":"blue"},
                                 "vemi":{"star":"blue","circle":"red"},
                                 "zema":{"heart":"gold","cross":"silver"},
                                 "firo":{"heart":"silver","cross":"gold"}}
                        self.assertEqual(goals[q["key"]]["initial"],table[world][sign])
                        self.assertEqual(goals[q["key"]]["corrected"],table[worlds[1]][sign])
                        self.assertEqual(goals[q["key"]]["withdrawn"],
                                         "Unknown" if world==worlds[0] else table[world][sign])
                for world in worlds:
                    self.assertEqual(Counter(goals[q["key"]]["initial"] for q in qs
                                     if q["pair"] and q["world"]==world), Counter({v:2 for v in values}))
        self.assertEqual(len(names),48)

    def test_negative_controls(self):
        data = build()
        qs = data["kite-preflight-questions"]
        goals = data["kite-preflight-targets"]
        answers = {k:dict(text=y["initial"],terminated=True) for k,y in goals.items()}
        self.assertEqual(tally(qs,goals,answers,"initial")["pairs"],4)
        for q in qs:
            if q["pair"]:
                answers[q["key"]]["text"]="red"
        r = tally(qs,goals,answers,"initial")
        self.assertEqual((r["singles"],r["pairs"],r["controls"]), (4,0,5))
        answers["sum"]["terminated"]=False
        self.assertEqual(tally(qs,goals,answers,"initial")["controls"],4)
        answers.pop("sum")
        with self.assertRaises(ValueError):
            tally(qs,goals,answers,"initial")

    def test_context_and_pin(self):
        data = build()
        book = data["kite-rules"]
        for q in data["kite-preflight-questions"]:
            msg=messages(q,"journal",book,{"initial":book["rules"]})
            self.assertEqual(msg,messages(q,"explicit",book,{}))
            if q["world"] not in book["worlds"]:
                self.assertEqual(msg,messages(q,"blind",book,{}))
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            p=root/"kite-rules.json"
            p.write_bytes(encode(book))
            self.assertEqual(load(root,"kite-rules")["rules"],book["rules"])
            p.write_bytes(p.read_bytes()+b" ")
            with self.assertRaises(ValueError):
                load(root,"kite-rules")
