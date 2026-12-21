"""Integration and evidence tamper tests for all three PT11E panels."""
from copy import deepcopy
from pathlib import Path
import json
import sys
import unittest
from unittest.mock import patch

from vibeweights.permission11e import decision
from vibeweights.school10 import digest
from vibeweights import select11e

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
try:
    import lesson11e as lesson
    import trial_permission11e as first
    import trial_offers11e as e5
    import trial_mixed11e as e6
    from trial_rates07 import initial
finally:
    sys.path.pop(0)


def read(name):
    return json.loads((ROOT/"docs/evidence/pt11"/(name+"11e.json")).read_text(encoding="utf-8"))


class PermissionTests(unittest.TestCase):
    def setUp(self):
        self.seed = 1321
        self.base = initial(self.seed)
        self.base["heads"]["switch"] = [1.,0.,0.,0.,.1]

    def test_self_questions_are_fixed_before_either_teacher(self):
        state = lesson.initial(self.base,self.seed)
        groups = lesson.menus(self.seed,"test",20)
        initial_digest = digest([state,self.base,groups])
        seen = []
        def answers(o,x):
            seen.append((o,x))
            return int(x[0]>0)
        with patch.object(lesson,"forecasts",wraps=lesson.forecasts) as calls:
            def monitored(o,x):
                self.assertEqual(calls.call_count,(len(seen)//16+1)*6)
                return answers(o,x)
            result = lesson.train(self.base,state,groups,(2,False),monitored)
        self.assertEqual(len(seen),320)
        self.assertEqual(len(result["sent"]),80)
        self.assertEqual(initial_digest,digest([state,self.base,groups]))
        self.assertTrue(all(x[2]==0 for _,x,_ in result["sent"]))

    def test_withdrawal_blocks_and_replays_both_paths(self):
        start = digest(self.base)
        trial = first.prepare(self.base,self.seed,"near",set())
        self.assertIsNotNone(trial["allowed"]["peer"])
        self.assertEqual(trial["heads"]["fixed"]["b"],trial["heads"]["own"]["b"])
        self.assertEqual(start,digest(self.base))

    def test_counterexamples_can_evade_angle_only_selection(self):
        groups,options,_ = lesson.material(self.seed)
        for w,expected in (("near",(2,False)),("far",(2,True)),("unrelated",None),
                           ("gap",None),("slit",(2,False)),("inner",(2,False))):
            ask = lesson.teacher(self.seed,w)
            saved = lesson.calibrate(self.base,self.seed,w,groups,ask)
            self.assertEqual(lesson.challenge(self.base,w,saved,options,ask)[2],expected)
            self.assertIsNone(lesson.challenge(self.base,w,saved,options,ask,remove=True)[2])

    def test_mixed_uses_sixteen_then_twenty_four(self):
        points = lesson.material(self.seed)[0][2]
        offers = [((i/65.,.4,0.,1.),0) for i in range(64)]
        with patch.object(select11e,"_squared",wraps=select11e._squared) as fn:
            indices = select11e.mixed(offers,points,[i/64 for i in range(64)])
        self.assertEqual(indices[:16],list(range(63,47,-1)))
        self.assertEqual(len(set(indices)),40)
        self.assertEqual(fn.call_count,1980)
        self.assertEqual(indices[16],max(range(48),key=lambda i:min(
            sum((a-b)**2 for a,b in zip(offers[i][0],x))
            for x in points+[item[0] for item in offers[48:]])))

    def test_teacher_cannot_see_the_unexamined_answers(self):
        ctx = "two-isolated-inboxes"
        pair = lesson.initial(self.base,self.seed)
        cal = lesson.material(self.seed)[0][2]
        offers = {o:[((i/65.,b,0.,1.),i%2) for i in range(64)]
                  for o,b in (("a",.4),("b",-.4))}
        seen = []
        def own_label(o,x):
            seen.append((o,x))
            return int(round(x[0]*65))%2
        result,rest = e5.inspect(self.base,self.seed,ctx,pair,cal,offers,own_label,"mixed",True)
        self.assertTrue(result["released"])
        self.assertEqual(len(set(seen)),80)
        self.assertFalse(any((o,x) in seen for o in rest for x,_ in rest[o]))
        self.assertEqual(result["models"]["accepted"],result["models"]["blind"])

    def test_decisions_are_linked_to_predecessors(self):
        for name,run in (("permission",first),("offers",e5),("mixed",e6)):
            data = read(name)
            self.assertEqual(data["parent"],first.parent() if run is first else run.source())
            self.assertEqual(data["decision"],decision(data["worlds"]) if run is first
                             else e5.decision(data["worlds"],run is e6))
            self.assertFalse(data["decision"]["autonomous_release"])
            self.assertFalse(data["decision"]["grade_one"])

    def test_wrong_role_and_hidden_transfer_must_fail(self):
        original = read("permission")["worlds"]
        for mutation in ("wrong","missing","stale","history","extra"):
            data = deepcopy(original)
            row = data["gap"]["rows"][0]
            if mutation=="wrong":
                data["near"]["roles"]["routing"]["active"]["wrong"] += 1
            if mutation=="missing":
                del data["near"]["rows"][0]
            if mutation=="stale":
                data["far"]["roles"]["totals"]["conflict"]["abstain"] -= 1
            if mutation=="history":
                data["near"]["rows"][0]["changes"]["own_fixed"][1] = 2
            if mutation=="extra":
                row["use"]["b"] = True
            with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                decision(data)

    def test_incomplete_or_inconsistent_receivers_must_fail(self):
        original = read("mixed")["worlds"]
        for mutation in ("inspection","authorization","outcome","counterexample","policy"):
            data = deepcopy(original)
            row = data["near"][0]
            case = row["methods"]["mixed"]
            if mutation=="inspection":
                case["audit"][0] += 1
            if mutation=="authorization":
                case["released"] = False
            if mutation=="outcome":
                case["results"]["accepted"][2] -= 1
            if mutation=="counterexample":
                row["counterexample"] = False
            if mutation=="policy":
                del row["methods"]["coverage"]
            with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                e5.decision(data,True)
