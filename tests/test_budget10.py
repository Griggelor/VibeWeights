from collections import Counter
from copy import deepcopy
from dataclasses import asdict
from pathlib import Path
import sys
import unittest

from vibeweights.school10 import School, choose, digest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
try:
    import trial_budget10 as trial
    import trial_school10 as lab
    from trial_rates07 import initial
finally:
    sys.path.pop(0)


class BudgetTest(unittest.TestCase):
    def test_scoring_only_uses_two_per_block(self):
        p = lab.proposal(101, 0, "root", "cycle", "src")
        for strategy in trial.CHEAP:
            seen = []
            def prob(model, subject, x):
                seen.append((subject, x))
                # Confidently wrong in the last subject, undecided in the first.
                return {"old_a": .5, "old_b": lab.verify(subject,x),
                        "new": 1-lab.verify(subject,x)}[subject]
            state = []
            model, selected, _, cost = choose(state, p, strategy, lambda m,s,row: m.append(row),
                                               prob, 101)
            expected = 0 if strategy == "sparse_margin" else 2
            self.assertEqual(selected, p.menu[expected].subject)
            self.assertEqual(seen, [(b.subject, x) for b in p.menu for x,_ in b.rows[:2]])
            self.assertEqual(model, list(p.menu[expected].rows))
            self.assertEqual(state, [])
            self.assertEqual(cost, dict(updates=8, kept_updates=8, forwards=6, copies=1))

    def test_direct_uses_eleven_distinct_examples_and_rotates(self):
        counts = Counter()
        for n in range(24):
            p = lab.proposal(101, n, "root", "direct11", "src")
            model, _, _, cost = choose([], p, "direct11", lambda m,s,row:m.append((s,row)),
                                        self.fail, 101)
            self.assertEqual(cost, dict(updates=11, kept_updates=11, forwards=0, copies=1))
            self.assertEqual(len(set(model)), 11)
            self.assertEqual(model[0][0], lab.TAUGHT[n%3])
            self.assertTrue(set(model) <= {(b.subject,row) for b in p.menu for row in b.rows})
            counts.update(s for s,_ in model)
        self.assertEqual(counts, {s:88 for s in lab.TAUGHT})

    def test_budget_and_failed_scores(self):
        for strategy in (*trial.CHEAP, "direct11"):
            with School(":memory:", course="budget", subjects=lab.TAUGHT, initial=initial(101),
                        strategy=strategy, seed=101, budget=22, limit=2) as school:
                def confirm(score):
                    n, stamp, _, _ = school.snapshot()
                    p = lab.proposal(101,n,stamp,strategy,"v1")
                    school.confirm(p, current_source=lambda:"v1", authorized=digest(asdict(p)),
                                   verify=lab.verify, step=lab.learn, probability=score)
                if strategy in trial.CHEAP:
                    with self.assertRaises(ValueError):
                        confirm(lambda *_: float("nan"))
                    self.assertEqual(school.snapshot()[0],0)
                confirm(lab.probability)
                self.assertEqual(school.snapshot()[3],22)
                with self.assertRaisesRegex(ValueError, "budget"):
                    confirm(self.fail)

    def test_thresholds(self):
        ref = dict(omitted=120, new=100)
        rows = [dict(omitted=120, new=110) for _ in range(5)] + [ref]*3
        def passes(xs):
            return trial.compare([(r,ref) for r in xs])["qualifies"]
        self.assertTrue(passes(rows))
        self.assertFalse(passes(rows[1:]+[ref]))
        self.assertFalse(passes(rows[:-1]+[dict(ref,new=40)]))
        for loss in (20,21):
            changed = deepcopy(rows)
            changed[0] = dict(omitted=120-loss, new=128)
            self.assertEqual(passes(changed), loss==20)
