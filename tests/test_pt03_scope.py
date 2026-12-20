from collections import Counter
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from pt03_material import material,manifest,PIN,FAMILIES,STATES,ORDERS
from pt03_score import bank,expected
from vibeweights.scoped_answer import respond
from vibeweights.scoped_selection import select


class TestScope(unittest.TestCase):
    def test_isolation_and_crossed_order(self):
        data=material()
        self.assertEqual(manifest(data),json.loads(PIN.read_bytes()))
        for f,(worlds,_,signs,values,*rest) in FAMILIES.items():
            oracle=data[f+"-oracle"]
            qs=oracle["rows"]
            inputs=data[f+"-dialogue"]
            book=oracle["book"]
            self.assertEqual(set(inputs),{"rules","correction","questions"})
            self.assertEqual(inputs["questions"],[q["question"] for q in qs])
            for w in worlds:
                applications=[q for q in qs if q["pair"] and q["world"]==w]
                self.assertEqual(Counter(oracle["targets"][q["key"]]["initial"] for q in applications),
                                 Counter(dict.fromkeys(values,2)))
                for q in applications:
                    other,=[x for x in qs if x["pair"]==q["pair"] and x!=q]
                    self.assertEqual(q["question"].replace(w,other["world"]),other["question"])
                    self.assertNotEqual(oracle["targets"][q["key"]]["initial"],
                                        oracle["targets"][other["key"]]["initial"])
            decisions={s:[expected(q,f,book,s) for q in qs] for s in STATES}
            prompts,indices,errors=bank(oracle,dict.fromkeys(ORDERS,decisions),f)
            self.assertFalse(errors)
            self.assertEqual(len(prompts),49)
            for q in qs:
                a,b=(prompts[indices[o+"-dialogue"][q["key"]]] for o in ORDERS)
                self.assertEqual(a[-1],b[-1])
                self.assertEqual(a[1::2],b[1::2])
                if q["world"] is not None:
                    self.assertTrue(a[0]["content"].endswith(inputs["rules"][0]))
                    self.assertTrue(b[0]["content"].endswith(inputs["rules"][1]))
                    self.assertTrue(a[2]["content"].endswith(inputs["rules"][1]))
                    self.assertTrue(b[2]["content"].endswith(inputs["rules"][0]))

    def test_selector_independent_of_keys_and_order(self):
        data=material()
        for f in FAMILIES:
            oracle=data[f+"-oracle"]
            book=oracle["book"]
            for state in STATES:
                facts=book["rules"].copy()
                if state!="initial":
                    facts[book["worlds"][0]]=book["correction"] if state=="corrected" else None
                for q in reversed(oracle["rows"]):
                    record=expected(q,f,book,state)
                    choice=select(q["question"],lambda w,s:facts.get(w) if s==f else None)
                    self.assertEqual(choice,record["choice"])

    def test_record_before_generation_and_no_guess(self):
        from vibeweights import scoped_answer
        for status in ("selected","missing","invalid","unruled","hidden","other"):
            events=[]
            with patch.object(scoped_answer,"from_journal",return_value=dict(status=status,rule="Rule.")):
                result=respond(None,"Question",lambda text:events.append(text) or "Generated",events.append)
            self.assertEqual(events[0]["status"],status)
            if status in ("other","selected"):
                self.assertEqual(events[1],"Rule. Question" if status=="selected" else "Question")
                self.assertEqual(result,"Generated")
            else:
                self.assertEqual(len(events),1)
                self.assertEqual(result,"Unknown")

    def test_application_restart(self):
        from pt03_route import plan
        data=material()
        for f in FAMILIES:
            oracle=data[f+"-oracle"]
            trace=plan(data[f+"-dialogue"])
            self.assertEqual(trace["ab"],trace["ba"])
            self.assertFalse(bank(oracle,trace,f)[2])
            row=trace["ab"]["initial"][0]
            row["choice"]["symbol"]="forged"
            self.assertEqual(bank(oracle,trace,f)[2],[["ab-initial",oracle["rows"][0]["key"]]])
