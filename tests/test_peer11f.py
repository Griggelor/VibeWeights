"""Integration boundaries, withdrawal and recomputable decisions for PT11F."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

from vibeweights import peer11f, request11f
from vibeweights.school10 import digest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
try:
    import lesson11f as lesson
    import trial_questions11f as f1
    import trial_feedback11f as f5
    import trial_requests11f as f6
    import trial_direction11f as f7
    from lesson11e import teacher
    from trial_rates07 import initial
finally:
    sys.path.pop(0)


def read(name):
    return json.loads((ROOT/"docs/evidence/pt11"/(name+"11f.json")).read_text(encoding="utf-8"))


class PeerTests(unittest.TestCase):
    def setUp(self):
        self.seed = 1701
        self.base = initial(self.seed)
        self.base["heads"]["switch"] = [1.,.1,.2,.3,0.]
        self.groups = lesson.material(self.seed)
        self.ask = teacher(self.seed,"far")

    def test_only_own_answers_and_simultaneous_selection(self):
        heads = lesson.initial(self.base,self.seed)
        stamp = digest([self.base,heads,self.groups])
        seen = []
        with patch.object(lesson.questions11f,"accept",wraps=lesson.questions11f.accept) as choose:
            def confirm(o,x):
                self.assertEqual(choose.call_count,2)
                seen.append((o,x))
                return int(o=="b")
            _,event,checks = lesson.advance(self.base,heads,self.groups[0],confirm,
                                          "uncertain","room",1,check=True)
        self.assertEqual(checks,24)
        self.assertEqual(len(seen),16)
        for o in ("a","b"):
            self.assertEqual(event[o]["labels"],[int(o=="b")]*8)
            self.assertEqual([x for who,x in seen if who==o],lesson.selected(self.groups[0],event,o))
        self.assertEqual(digest([self.base,heads,self.groups]),stamp)

    def test_replay_is_bound_to_both_pools_and_mode(self):
        args = self.base,self.seed,"far"
        data = lesson.course(*args,"uncertain",self.groups,self.ask)
        altered = deepcopy(self.groups)
        altered[14]["b"].reverse()
        for mode,groups in (("random",self.groups),("uncertain",altered)):
            with self.assertRaises(ValueError):
                lesson.course(*args,mode,groups,self.ask,resume=data["checkpoint"])
        fixed,_,details = lesson.withdraw_one(*args,self.groups,self.ask,data)
        self.assertTrue(details["exact"])
        self.assertEqual(digest(fixed["b"]),digest(data["heads"]["b"]))

    def test_feedback_has_no_teacher_or_forecast_field(self):
        event = {o:dict(offer=list(range(8)),chosen=[0,1,2,3,4,5,32,35]) for o in "ab"}
        actual = f5.feedback("learned",self.groups[0],event,{})
        shifted = f5.feedback("shuffled",self.groups[0],event,{})
        for o in "ab":
            self.assertEqual([i for i,(_,bit) in enumerate(actual[o]) if bit],[0,3])
            self.assertEqual([i for i,(_,bit) in enumerate(shifted[o]) if bit],[0,5])
        for o in "ab":
            event[o]["labels"] = [1]*8
        self.assertEqual(actual,f5.feedback("learned",self.groups[0],event,{}))

    def test_learned_sender_only_models_the_recipient(self):
        groups = lesson.material(self.seed,f5.VERSION)
        args = self.base,self.seed,"far","learned",groups
        run = f5.adaptive(*args,self.ask)
        other = f5.adaptive(*args,teacher(self.seed,"near"))
        self.assertEqual(run["heads"]["a"],other["heads"]["a"])
        self.assertEqual([e["b"]["offer"] for e in run["events"]],
                         [e["b"]["offer"] for e in other["events"]])
        revised,stale,_ = f5.revise(self.base,self.seed,"far",groups,self.ask,run)
        self.assertEqual(revised["b"],stale["b"])
        log,receipt = deepcopy(run["checkpoint"])
        x,v = log[0]["bits"]["b"][0]
        log[0]["bits"]["b"][0] = (x,not v)
        with self.assertRaises(ValueError):
            f5.adaptive(*args,self.ask,resume=(log,receipt))

    def test_request_or_abstain(self):
        own = self.groups[0]["a"]
        limited = [(x,y,z/10,1.) for x,y,z,_ in own]
        self.assertEqual(request11f.need(limited),2)
        self.assertIsNone(request11f.need([(x,y/10,z,1.) for x,y,z,_ in limited]))
        with self.assertRaises(ValueError):
            request11f.suggest(own,True)
        invented = request11f.invent(limited,2)
        self.assertEqual([v[2] for v in invented],[-1.,1.]*4)
        scores = [.5]*32
        self.assertEqual(request11f.take(2,limited,scores,invented,[.5]*8),
                         [0,1,2,3,4,32,33,34])
        self.assertEqual(request11f.take(None,limited,scores,invented,[.5]*8),list(range(8)))

    def test_new_context_falls_back_only_if_necessary(self):
        own = self.groups[0]["a"]
        axis = (0.,0.,1.)
        empty = [(x,y,0.,1.) for x,y,_,_ in own[:8]]
        strong = [(x,y,.9,1.) for x,y,_,_ in own[:8]]
        self.assertEqual(f7.compose("adaptive",axis,own,empty)[0],"synth")
        self.assertEqual(f7.compose("adaptive",axis,own,strong[:2]+empty[2:])[0],"synth")
        self.assertEqual(f7.compose("adaptive",axis,own,strong[:3]+empty[3:])[0],"borrow")
        self.assertEqual(f7.compose("adaptive",None,own,empty),("none",empty))

    def test_direction_training_uses_the_supplied_policy(self):
        groups = f7.classroom(self.seed,"shared")
        stamp = digest(self.base)
        runs,_ = f7.prepare(self.base,self.seed,"near","shared",groups,set())
        for row in runs["adaptive"]["events"]:
            self.assertEqual([row[o]["source"] for o in "ab"],["synth","synth"])
        self.assertEqual(stamp,digest(self.base))

    def test_all_evidence_uses_the_intended_sources(self):
        for name,module in (("questions",f1),("feedback",f5),("requests",f6),("direction",f7)):
            report = read(name)
            self.assertEqual(report["parent"],module.parent())
            self.assertEqual(report["protocol"],module.VERSION)
            result = (peer11f.decision(report["worlds"]) if module is f1 else
                      module.decision(report["worlds"] if module is f5 else report["groups"]))
            self.assertEqual(result,report["decision"])
            self.assertFalse(result["grade_one"] or result["autonomous_release"])

    def test_invalid_budget_control_and_source_rejected(self):
        data = read("questions")["worlds"]
        data["near"][0]["roles"]["active8"]["labels"] = 20
        with self.assertRaises(ValueError):
            peer11f.decision(data)
        data = read("feedback")["worlds"]
        del data["near"][0]["results"]["shuffled"]
        with self.assertRaises(ValueError):
            f5.decision(data)
        data = read("requests")["groups"]
        data["split"]["near"][0]["withdrawal"]["decisions"][1] = 1
        with self.assertRaises(ValueError):
            f6.decision(data)
        data = read("direction")["groups"]
        data["split"]["near"][0]["results"]["raw"]["sources"] = [0,0,48,0]
        with self.assertRaises(ValueError):
            f7.decision(data)
