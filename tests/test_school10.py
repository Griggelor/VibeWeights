"""Contract checks for the PT10 teaching session and its experiment."""
from copy import deepcopy
from dataclasses import asdict, replace
from pathlib import Path
import sys
import tempfile
import unittest

from vibeweights.school10 import School, choose, digest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
try:
    import trial_school10 as lab
    from trial_rates07 import initial
finally:
    sys.path.pop(0)


class SchoolTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.path = self.root / "school.sqlite"
        self.options = dict(course="one", subjects=lab.TAUGHT, initial=initial(101),
                            strategy="progress", seed=101, budget=240, limit=2)

    def open(self, **kw):
        return School(self.path, **(self.options | kw))

    def menu(self, school):
        n, stamp, _, _ = school.snapshot()
        return lab.proposal(101, n, stamp, school.strategy, "live")

    def commit(self, school, menu, **kw):
        defaults = dict(authorized=digest(asdict(menu)), current_source=lambda: "live",
                        verify=lab.verify, step=lab.learn, probability=lab.probability)
        return school.confirm(menu, **(defaults | kw))

    def test_choice_is_one_isolated_copy(self):
        with self.open() as school:
            menu = self.menu(school)
            orig = school.snapshot()[2]
            expected = []
            for block in menu.menu:
                model = deepcopy(orig)
                for row in block.rows:
                    lab.learn(model, block.subject, row)
                expected.append(model)
            self.commit(school, menu)
            event, = school.history()
            idx = event["utility"].index(max(event["utility"]))
            self.assertEqual(event["selected"], lab.TAUGHT[idx])
            self.assertEqual(expected[idx], school.snapshot()[2])
            self.assertEqual(orig, self.options["initial"])
            self.assertEqual(orig["heads"]["omitted"], expected[idx]["heads"]["omitted"])

    def test_ledger_of_work(self):
        with self.open() as school:
            for strategy in lab.ARMS:
                calls = []
                def observe(model, subject, x):
                    calls.append(subject)
                    return .5
                _, _, _, cost = choose({}, self.menu(school), strategy,
                                       lambda m, s, r: calls.append(s), observe, 101)
                expected = {"progress": (24,72,3,8), "direct": (60,0,1,60),
                            "uncertain": (8,24,1,8)}.get(strategy, (8,0,1,8))
                self.assertEqual(tuple(cost[k] for k in ("updates","forwards","copies","kept_updates")),
                                 expected)
                self.assertEqual(len(calls), sum(expected[:2]))
                self.assertNotIn("omitted", calls)

    def test_late_source_change_rolls_back(self):
        with self.open() as school:
            before = school.snapshot()
            for observations in (["stale"], ["live", "withdrawn"]):
                with self.assertRaises(ValueError):
                    self.commit(school, self.menu(school), current_source=iter(observations).__next__)
                self.assertEqual(before, school.snapshot())
                self.assertFalse(school.db.in_transaction)

    def test_invalid_material_before_update(self):
        with self.open() as school:
            p = self.menu(school)
            b = p.menu[0]
            x,y = b.rows[0]
            invalid = (replace(b, split="exam"), replace(b, subject="omitted"),
                       replace(b, rows=((x,1-y),)+b.rows[1:]),
                       replace(b, rows=b.rows[:-1]), replace(b, source=p.probes[0].source),
                       replace(b, rows=p.probes[0].rows))
            for bad in invalid:
                with self.assertRaises(ValueError):
                    self.commit(school, replace(p, menu=(bad,)+p.menu[1:]), step=self.fail)
            with self.assertRaisesRegex(ValueError, "unauthorized"):
                self.commit(school, p, authorized="changed")
            self.assertEqual(school.history(), [])

    def test_crash_and_retry(self):
        def abort(model, subject, row):
            lab.learn(model, subject, row)
            raise RuntimeError("interrupt")
        with self.open() as school:
            p = self.menu(school)
            with self.assertRaises(RuntimeError):
                self.commit(school, p, step=abort)
            with self.assertRaises(ValueError):
                self.commit(school, p, probability=lambda *_: float("nan"))
        with self.open() as school:
            self.assertEqual(school.snapshot()[0], 0)
            self.commit(school, p)
            with self.assertRaisesRegex(ValueError, "stale"):
                self.commit(school, p)
            self.commit(school, self.menu(school))
            with self.assertRaisesRegex(ValueError, "finished"):
                self.commit(school, self.menu(school))
            self.assertEqual(len(school.history()), 2)

    def test_budget_before_work(self):
        with self.open(budget=119) as school:
            with self.assertRaisesRegex(ValueError, "budget"):
                self.commit(school, self.menu(school), step=self.fail)
            self.assertEqual(school.snapshot()[3], 0)

    def test_journal_origin_and_corruption(self):
        with self.open() as school:
            self.commit(school, self.menu(school))
        for kw in (dict(strategy="cycle"), dict(seed=102), dict(course="other"), dict(limit=5)):
            with self.assertRaises(ValueError):
                self.open(**kw).db.close()
        with self.open() as school, school.db:
            school.db.execute("UPDATE lessons10 SET model='{}' WHERE n=0")
        with self.assertRaisesRegex(ValueError, "invalid school history"):
            self.open().db.close()

    def test_tail_loss(self):
        with self.open() as school, school.db:
            self.commit(school, self.menu(school))
            school.db.execute("DELETE FROM lessons10 WHERE n=1")
        with self.assertRaisesRegex(ValueError, "tail"):
            self.open().db.close()

    def test_resume_matches_uninterrupted_course(self):
        start = initial(101)
        source = digest([lab.COURSE, 101, "teacher-1"])
        with self.open(course=lab.COURSE, budget=120*lab.ROUNDS, limit=lab.ROUNDS) as school:
            for _ in range(14):
                p = replace(self.menu(school), source=source)
                self.commit(school, p, current_source=lambda: source)
        expected = lab.teach(self.root / "fresh", start, 101, "progress")
        for _ in range(2):
            self.assertEqual(expected, lab.teach(self.path, start, 101, "progress"))

    def test_exam_examples_are_unseen(self):
        for seed in lab.SEEDS:
            exam = {tuple(x) for s in lab.SUBJECTS for x,_ in lab.examples(s,"pt10-exam",128,seed)}
            self.assertEqual(len(exam), 512)
            for s in lab.TAUGHT:
                for split, count in (("teach",24), ("probe",24), ("delay",8)):
                    for n in range(count):
                        self.assertTrue(exam.isdisjoint(x for x,_ in lab.block(seed,n,split,s).rows))
            for s in lab.SUBJECTS[:3]:
                self.assertTrue(exam.isdisjoint(tuple(x) for x,_ in lab.examples(s,"pretrain",200,seed)))
