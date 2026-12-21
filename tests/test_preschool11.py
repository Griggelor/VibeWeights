"""Small regression and adversarial checks, no full retraining needed."""
from copy import deepcopy
from dataclasses import replace
import json
from pathlib import Path
import sys
import tempfile
import unittest

from vibeweights.preschool11 import Answer, Witness, admit, answer, read
from vibeweights.readiness10 import Evidence, Invalid
from vibeweights.school10 import digest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
try:
    import trial_preschool11 as lab
    import trial_questions11 as follow
    from preschool_course11 import course
    from trial_rates07 import initial
finally:
    sys.path.pop(0)


TEXT = ("Anfang: Maus 5, Rabe 3, Eule 2. Maus liegt unter dem Tuch. "
        "Maus heißt jetzt Frosch. Frosch und Rabe tauschen Schilder. "
        "Schalter 0.1,0,0: Rabe wuselt Frosch. Wie hieß Rabe zuerst? "
        "Wie viele Kugeln enthält Rabe? Enthält Rabe mehr Kugeln als Frosch?")


class Preschool(unittest.TestCase):
    def setUp(self):
        self.group = lab.lesson(0, lab.WORLDS[0])
        self.book = self.group["taught"]

    def test_strict_relation_after_renaming_and_transfer(self):
        self.assertEqual(answer(self.book, "room-0", TEXT, lambda x: True),
                         Answer("Maus", True, 4, False))
        self.assertEqual(answer(self.book, "room-0", TEXT, lambda x: False),
                         Answer("Maus", False, 5, True))

    def test_query_visible_other(self):
        text = TEXT.replace("Wie hieß Rabe", "Wie hieß Frosch").replace(
            "enthält Rabe", "enthält Frosch").replace("Enthält Rabe mehr Kugeln als Frosch",
                                                       "Enthält Frosch mehr Kugeln als Eule")
        self.assertEqual(answer(self.book, "room-0", text, lambda x: True),
                         Answer("Rabe", True, 4, True))

    def test_withdraw_answers_separately(self):
        got = answer(self.group["withdrawn"], "room-0", TEXT, lambda x: True)
        self.assertEqual(got, Answer("Maus", True, 4, None))
        self.assertEqual(self.group["retaught"], self.book)
        with self.assertRaises(Invalid):
            Evidence.loads(self.book.dumps(), "room-0", self.group["withdrawn"].records)

    def test_unknown_stale_and_duplicate_labels(self):
        for old, new in (("Maus liegt", "Biber liegt"), ("jetzt Frosch", "jetzt Eule"),
                         ("Rabe wuselt", "Maus wuselt"), ("als Frosch", "als Dachs"),
                         ("als Frosch", "als Rabe"), ("enthält Rabe", "enthält Maus"),
                         ("Frosch und Rabe", "Frosch und Frosch")):
            with self.subTest(new=new), self.assertRaises(Invalid):
                read(TEXT.replace(old,new))

    def test_bad_signal_and_multiple_events(self):
        for value in ("nan,0,0", "inf,0,0", "1.1,0,0", "0,0", "0,0,0,0",
                      "0,0,0: Rabe wuselt Frosch. Schalter 0,0,0"):
            with self.assertRaises(Invalid):
                read(TEXT.replace("0.1,0,0",value))
        with self.assertRaises(Invalid):
            answer(self.book, "room-0", TEXT, lambda x: 1)

    def test_no_cross_world_queries(self):
        with self.assertRaises(Invalid):
            answer(self.book, "room-1", TEXT, lambda x: True)

    def test_witness_failures_and_common_error(self):
        one = Witness("left", "room-0", 1, lab.demo("daxelt", "plus"))
        two = replace(one, origin="right")
        fake = replace(two, text=lab.demo("daxelt", "minus"))
        for reports in ((), (one,), (one,two,one), (one,one), (one,fake),
                        (one,replace(two,revision=2)), (one,replace(two,world="room-1")),
                        (fake,replace(fake,origin="left"))):
            with self.assertRaises(Invalid):
                admit(Evidence(one.world), "a", 1, one.text, reports)

    def test_wrong_trusted_observation_remains_a_risk(self):
        text = lab.demo("daxelt","minus")
        reports = tuple(Witness(s, "room-0", 1, text) for s in ("a","b"))
        wrong = admit(Evidence("room-0"), "a", 1, text, reports)
        self.assertTrue(all(h["daxelt"] == "minus" for h in lab.hypotheses(wrong)))

    def test_every_world_against_independent_reference(self):
        for fresh in (False,True):
            cases = list(lab.panel(500, fresh))
            for j,(text,signal,targets) in enumerate(cases):
                self.assertEqual(tuple(-x for x in signal), cases[j^1][1])
                for i,roles in enumerate(lab.WORLDS):
                    book = lab.lesson(i,roles)["taught"]
                    got = answer(book, book.world, text, lambda x: 5*x[0]-7*x[1]+3*x[2] > 0)
                    self.assertEqual(got, targets[i])
                    self.assertNotEqual(got.quantity, cases[j^1][2][i].quantity)

    def test_new_head_and_completed_journal(self):
        model = initial(371)
        model["heads"]["switch"] = [0.]*5
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            unchanged = deepcopy(model)
            states, rows, signals = course(root, 371, model, "cycle")
            self.assertEqual(len(signals),1536)
            self.assertEqual(len(rows),256)
            self.assertEqual(unchanged, model)
            self.assertNotEqual(states[96]["heads"]["switch"], model["heads"]["switch"])
            self.assertNotEqual(states[96]["shared"], model["shared"])
            with self.assertRaises(ValueError):
                course(root, 371, model, "cycle")

    def test_question_selection_and_overlap(self):
        model = initial(44)
        model["heads"]["switch"] = [2.,3.,1.,0.,0.]
        pool = [(i/32.,0.,0.,1.) for i in range(32)]
        before = digest(model)
        got = follow.choose(model, pool, "uncertain")
        self.assertEqual(len(got), 8)
        self.assertEqual(got,sorted(set(got)))
        margins = [abs(lab.probability(model,"switch",x)-.5) for x in pool]
        self.assertEqual(sorted(margins[i] for i in got), sorted(margins)[:8])
        self.assertEqual(digest(model), before)
        with self.assertRaises(ValueError):
            follow.choose(model, pool[:31]+pool[:1], "uncertain")

    def test_recompute_reports(self):
        folder = lab.ROOT/"docs/evidence/pt11"
        a,b = [json.loads((folder/(name+".json")).read_text(encoding="utf-8"))
               for name in ("preschool11","questions11")]
        self.assertEqual(digest(a), b["parent"])
        for report in (a,b):
            for name, row in report["totals"].items():
                paired = report["hits_by_seed"][name]
                self.assertEqual(len(paired),16)
                self.assertEqual(sum(paired), row["complete"])
                self.assertEqual(row["answers"], row["complete"] + row["masked"])
            self.assertFalse(report["decision"]["autonomous_release"])
        self.assertEqual(a["decision"], lab.decision(a["totals"],a["transitions"],a["hits_by_seed"]))
        self.assertEqual(b["decision"], follow.decision(b["hits_by_seed"],b["totals"]))

    def test_incomplete_measurement_fails_closed(self):
        folder = lab.ROOT/"docs/evidence/pt11"
        a,b = [json.loads((folder/(name+".json")).read_text(encoding="utf-8"))
               for name in ("preschool11","questions11")]
        del a["transitions"]["omitted_spaced24"]
        with self.assertRaises(ValueError):
            lab.decision(a["totals"], a["transitions"], a["hits_by_seed"])
        b["hits_by_seed"]["random"].pop()
        with self.assertRaises(ValueError):
            follow.decision(b["hits_by_seed"], b["totals"])

    def test_journal_corruption_detected(self):
        import sqlite3
        model = initial(312)
        model["heads"]["switch"] = [0.]*5
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            course(root, 312, model, "cycle")
            db = sqlite3.connect(next(root.glob("*.db")))
            with db:
                db.execute("UPDATE lessons10 SET model='{}' WHERE n=24")
            db.close()
            with self.assertRaisesRegex(ValueError, "invalid school history"):
                course(root, 312, model, "cycle")
