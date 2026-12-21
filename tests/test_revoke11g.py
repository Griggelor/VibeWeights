"""Small deterministic classroom for the PT11G withdrawal auditor."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

from vibeweights import guard11e, progress11g
from vibeweights.school10 import digest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
try:
    from lesson11g import course, material
    from revoke11g import revoke
    from trial_rates07 import initial
finally:
    sys.path.pop(0)


class WithdrawalTests(unittest.TestCase):
    def setUp(self):
        self.base = initial(71)
        self.base["heads"]["switch"] = [1., 0., 0., 0., 0.]
        self.heads = {o: ([1., 0., 0., 0., 0.], [0.]*4) for o in ("a", "b")}
        self.calls = []
        self.mix_round = 10

    def rerun(self, resume=None, remove=None):
        self.calls.append((resume is not None, remove))
        heads = deepcopy(self.heads)
        events = []
        if resume is not None:
            prefix, proof = resume
            heads = guard11e.restore(self.base, "room", 8, prefix, *proof)
            events = deepcopy(prefix)
        for n in range(len(events)+1, 25):
            event = {}
            for o in ("a", "b"):
                history = [(e[o]["source"], e[o]["gain"]) for e in events]
                order = ("own", "mix", "peer", "make")
                source = progress11g.select("progress", history, order)
                gains = {9: .06, 10: .03, 11: -.06, 12: .001, 15: .006}
                if self.mix_round == 24:
                    gains = {n: .1} if source == "mix" else {}
                entry = dict(offer=list(range(8)), source=source,
                             estimate=progress11g.estimate(history, source),
                             axis=2 if n == self.mix_round else None,
                             points=[(i/10., -.5, order.index(source)/10., 1.) for i in range(6)],
                             labels=[1, 0, 1, None, 0, 1], probe=[0, 1], gain=gains.get(n, 0.))
                if remove and o == remove[1]:
                    at, _, kind, i = remove
                    if n == at:
                        if kind == "probe":
                            entry["probe"][i] = None
                            entry["gain"] = None
                        else:
                            entry["labels"][i] = None
                            entry["gain"] = -.02
                    if n == at+1:
                        heads[o][0][4] = .25
                event[o] = entry
            events.append(event)
            if n == 8:
                resume = (events.copy(), guard11e.seal(self.base, "room", 8, heads, events))
        return dict(origin="room", heads=heads, events=events, checkpoint=resume,
                    proof=guard11e.seal(self.base, "room", 24, heads, events))

    @staticmethod
    def grade(heads):
        return {o: [h[0][4] > 0] + [False]*511 for o, h in heads.items()}

    def test_independent_withdrawals_include_zero_and_skip_outage(self):
        run = self.rerun()
        stamp = digest([run, self.base])
        def grade(heads):
            self.assertEqual(len(self.calls), 6)
            return self.grade(heads)
        result = revoke(self.base, run, self.rerun, grade)
        self.assertEqual(stamp, digest([run, self.base]))
        for kind, n, i in (("train", 10, 4), ("probe", 9, 0)):
            switches = result[kind]["switches"]
            self.assertGreater(switches, 0)
            self.assertEqual(result[kind], dict(round=n, switches=switches, questions=switches,
                                                changed=1, exact=True))
            for restart in (True, False):
                self.assertIn((restart, (n, "a", kind, i)), self.calls)

    def test_no_late_mixed_label_is_reported(self):
        self.mix_round = None
        result = revoke(self.base, self.rerun(), self.rerun, self.grade)
        self.assertIsNone(result["train"])
        self.assertTrue(result["probe"]["exact"])

    def test_last_round_has_no_later_questions(self):
        self.mix_round = 24
        result = revoke(self.base, self.rerun(), self.rerun, self.grade)
        self.assertEqual(result["train"], dict(round=24, switches=0, questions=0,
                                               changed=0, exact=True))

    def test_matching_replays_cannot_hide_stale_reward_or_leaks(self):
        for fault in ("earlier", "probe", "same", "partner", "replacement", "offer", "stale"):
            def broken(resume=None, remove=None):
                run = self.rerun(resume, remove)
                if remove and remove[2] == "probe":
                    rows = run["events"]
                    if fault == "earlier":
                        rows[7]["a"]["estimate"] = .9
                    if fault == "probe":
                        rows[8]["a"]["gain"] = .01
                    if fault == "same":
                        rows[8]["a"]["points"].reverse()
                    if fault == "partner":
                        rows[12]["b"]["gain"] = .4
                    if fault == "replacement":
                        rows[8]["a"]["probe"][0] = 1
                    if fault == "stale":
                        rows[11]["a"]["estimate"] = .9
                    if fault == "offer":
                        rows[12]["a"]["offer"].reverse()
                    run["proof"] = guard11e.seal(self.base, "room", 24, run["heads"], rows)
                return run
            with self.subTest(fault=fault), self.assertRaises(ValueError):
                revoke(self.base, self.rerun(), broken, self.grade)

    def test_resume_must_match_fresh_training(self):
        def divergent(resume=None, remove=None):
            run = self.rerun(resume, remove)
            if resume and remove:
                run["heads"]["a"][0][4] = .9
            return run
        with self.assertRaisesRegex(ValueError, "retraining differs"):
            revoke(self.base, self.rerun(), divergent, self.grade)

    def test_course_replays_with_changed_cache_boundaries(self):
        # Independent test fixture outside the evaluation cohort. A constant
        # teacher and an inert exam isolate the checkpoint and event adapters.
        seed = 3141
        data = material(seed, "split", set())
        data[1]["a"] = ("own", "mix", "make", "peer")

        def rerun(resume=None, remove=None):
            return course(self.base, seed, "test", "progress", data,
                          lambda o, x: int(o == "b"), resume=resume, remove=remove)

        def inert(heads):
            return {o: [False]*512 for o in heads}

        result = revoke(self.base, rerun(), rerun, inert)
        self.assertTrue(result["probe"]["exact"])
        self.assertTrue(result["train"]["exact"])

    def test_changed_core_and_unsealed_weights_are_rejected(self):
        run = self.rerun()
        changed = deepcopy(self.base)
        changed["shared"][1][1] += .01
        with self.assertRaises(ValueError):
            revoke(changed, run, self.rerun, self.grade)
        run["heads"]["a"][0][4] = 1.
        with self.assertRaisesRegex(ValueError, "unsealed"):
            revoke(self.base, run, self.rerun, self.grade)
