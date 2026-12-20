from collections import Counter
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from scope_pt02 import (FAMILIES, PIN, SPLITS, build, revised, manifest, load, prepare,
                        NAMES, FORMAT, SCOPE, diagnostic, encode)
from check_pt02 import verify, read, DIRECTORY
from confirm_pt02 import inputs
from pt02_score import tally


class ScopeTests(unittest.TestCase):
    def test_fresh_material(self):
        old=build()
        files=revised()
        self.assertEqual(manifest(files),json.loads(PIN.read_bytes()))
        for f,(worlds,_,signs,values,*rest) in FAMILIES.items():
            self.assertTrue(all(n not in str(old) for n in NAMES[f]))
            self.assertEqual(old[f+"-preflight-questions"],files[f+"-diagnostic"])
            self.assertEqual(old[f+"-rules"],files[f+"-rules"])
            self.assertEqual(len(files[f+"-lessons"]),3)
            for s in SPLITS:
                qs=files[f+"-"+s+"-questions"]
                goals=files[f+"-"+s+"-targets"]
                if s!="preflight":
                    self.assertEqual(goals,old[f+"-"+s+"-targets"])
                self.assertEqual(len(qs),13)
                self.assertEqual(len({q["pair"] for q in qs if q["pair"]}),4)
                for q in qs:
                    if q["world"]:
                        self.assertTrue(q["question"].startswith(SCOPE) and q["question"].endswith(FORMAT))
                    if q["pair"]:
                        other,=[p for p in qs if p["pair"]==q["pair"] and p!=q]
                        self.assertEqual(q["question"].replace(q["world"],other["world"]),other["question"])
                        table={"nalo":{"star":"red","circle":"blue"},"vemi":{"star":"blue","circle":"red"},
                               "zema":{"heart":"gold","cross":"silver"},"firo":{"heart":"silver","cross":"gold"}}
                        sign,=[sign for sign in signs if sign in q["question"]]
                        y=goals[q["key"]]
                        self.assertEqual(y["initial"],table[q["world"]][sign])
                        self.assertEqual(y["corrected"],table[worlds[1]][sign])
                        self.assertEqual(y["withdrawn"],"Unknown" if q["world"]==worlds[0] else y["initial"])
                for w in worlds:
                    self.assertEqual(Counter(goals[q["key"]]["initial"] for q in qs if q["world"]==w
                                             and q["pair"]),Counter(dict.fromkeys(values,2)))

    def test_archive_and_crossed_controls(self):
        self.assertFalse(verify())
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp)/"inputs"
            prepare(d)
            for f in FAMILIES:
                report=read(DIRECTORY/("pt02_preflight-"+f),"report")
                rows=list(inputs(d,f,report["states"]))
                self.assertEqual(len(rows),94)
                self.assertEqual(len({encode(r["messages"]) for r in rows}),55)
                old={(r["arm"],r["key"]):r["messages"] for r in report["rows"]}
                groups=Counter()
                for r in diagnostic(load(d,f+"-diagnostic"),load(d,f+"-rules")):
                    groups[r["scope"],r["format"]]+=1
                    if not r["scope"] and not r["format"]:
                        self.assertEqual(r["messages"],old[r["arm"],r["key"]])
                self.assertEqual(groups,Counter({(s,b):4 for s in (False,True) for b in (False,True)}))

    def test_period_still_fails(self):
        data=revised()
        q=data["kite-preflight-questions"]
        g=data["kite-preflight-targets"]
        a={k:dict(text=y["initial"],terminated=True) for k,y in g.items()}
        a["foreign"]["text"]="Unknown."
        self.assertEqual(tally(q,g,a,"initial")["controls"],4)
