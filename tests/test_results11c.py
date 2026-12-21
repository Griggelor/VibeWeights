"""Cross-report provenance, negative controls and switch-isolation checks."""
from copy import deepcopy
import json
import math
from pathlib import Path
import sys
import unittest

from vibeweights.local11c import direction, local, pack, project, restore
from vibeweights.pt11c import decision, REFERENCE, FROZEN
from vibeweights.school10 import digest, encode

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
try:
    import trial_pt11c as trial
    import trial_local11c as c4
    import trial_projected11c as c5
    import imagine11c
    import trial_rates07 as net
finally:
    sys.path.pop(0)


class Transfer(unittest.TestCase):
    def setUp(self):
        self.base = net.initial(1731)
        self.base["heads"]["switch"] = [3.,4.,0.,0.,.1]

    def test_exact_direction_and_orthogonal_residual(self):
        moved = deepcopy(self.base)
        head = moved["heads"]["switch"]
        u = direction(head)
        offset = [.5,.2,-.3,.6]
        for i,row in enumerate(moved["shared"]):
            for j in range(4):
                row[j] += u[i]*offset[j]+[.4,-.3,0.,0.][i]*(j+1)
        value = project(self.base,moved)
        self.assertLess(math.dist(value,offset),1.e-12)
        restored = local(self.base,head,value)
        self.assertEqual(list(restored["heads"]),["switch"])
        for j in range(4):
            self.assertAlmostEqual(sum(u[i]*(moved["shared"][i][j]-restored["shared"][i][j])
                                       for i in range(4)),0.)

    def test_snapshot_is_local_and_bound_to_the_source(self):
        prior = deepcopy(self.base)
        payload, token = c5.fit(self.base, 1137, "uncertain")
        body, stamp = pack(self.base,payload,token,1137)
        head, offset = restore(self.base,body,stamp,1137,token)
        self.assertEqual(len(head)+len(offset),9)
        self.assertEqual(payload,encode([head,offset]))
        self.assertEqual(self.base,prior)
        for args in ((prior,body+" ",stamp,1137,token), (prior,body,stamp,1136,token),
                     (prior,body,stamp,1137,"stale"),(net.initial(2),body,stamp,1137,token)):
            with self.assertRaises(ValueError):
                restore(*args)

    def test_new_core_requires_explicit_application(self):
        payload, _ = c5.fit(self.base, 1731, "random")
        head, offset = json.loads(payload)
        first = local(self.base,head,offset)
        self.base["shared"][0][0] += .5
        after = local(self.base,head,offset)
        self.assertAlmostEqual(after["shared"][0][0]-first["shared"][0][0],.5)
        with self.assertRaises(ValueError):
            local(self.base,[0.]*5,offset)
        with self.assertRaises(ValueError):
            local(self.base,head,[math.inf]*4)

    def test_mix_orders_originals_first(self):
        pool = next(trial.core.pools(9031))
        self.base["shared"][0] = self.base["shared"][1] = [1.,0.,0.,0.]
        self.base["heads"]["switch"][-1] = 0.
        batch, made = imagine11c.propose(self.base,pool,True)
        self.assertEqual(batch[:4],sorted(pool,key=lambda x: abs(x[0]))[:4])
        self.assertEqual(made,4)
        self.assertTrue(set(batch[4:]).isdisjoint(pool))


class Reports(unittest.TestCase):
    def setUp(self):
        folder = trial.ROOT/"docs/evidence/pt11"
        self.a, self.b, self.c = (json.loads((folder/(name+".json")).read_text(encoding="utf-8"))
                                  for name in ("pt11c","local11c","projected11c"))

    def test_recompute_all_gates_and_parents(self):
        self.assertEqual(self.a["parent"],trial.prerequisites())
        self.assertEqual(decision(self.a),self.a["decision"])
        for data, module in ((self.b,c4),(self.c,c5)):
            self.assertEqual(encode(module.aggregate(data["rows"])), encode(data))
            self.assertFalse(data["decision"]["autonomous_release"])

    def test_corrupt_marks_and_stale_repair(self):
        for path, replacement in ((("scores","before",0,0,1),1),
                                  (("scores",REFERENCE+"@24",0,1,1),-1),
                                  (("work","updates"),193),
                                  (("stories",REFERENCE,"hard","total"),0),
                                  (("replay",0,"exact_retrain"),False),
                                  (("generated",0),193)):
            report = deepcopy(self.a)
            target = report
            for key in path[:-1]:
                target = target[key]
            target[path[-1]] = replacement
            with self.assertRaises(ValueError):
                decision(report)

    def test_frozen_core_only_allows_the_two_practised_heads_to_change(self):
        rows = self.a["scores"][FROZEN+"@96later"]
        self.assertGreater(sum(sum(r[j][1:]) for r in rows for j in (1,2)),0)
        self.assertEqual(sum(sum(r[j][1:]) for r in rows for j in (3,4)),0)
        hits = rows[0][3][0]
        rows[0][3] = [hits-1,1,0]
        with self.assertRaises(ValueError):
            decision(self.a)

    def test_duplicate_seeds_and_missing_controls(self):
        for data,module in ((self.b,c4),(self.c,c5)):
            rows = data["rows"]
            with self.assertRaises(ValueError):
                module.decision([rows[0]]*16)
            latest = rows[0]["scores"]["fresh"]
            del latest["full"]
            with self.assertRaises(ValueError):
                module.decision(rows)

    def test_threshold_uses_both_checkpoints(self):
        rows = self.c["rows"]
        for amount, expected in ((40,True),(41,False)):
            rest = amount
            for row in rows:
                group = row["scores"]["fresh"]
                hits,lost,gained = group["full"]
                diff = min(rest,hits-lost)
                group["online"] = [hits-diff,lost+diff,gained]
                rest -= diff
            self.assertEqual(rest,0)
            self.assertEqual(c5.decision(rows)["comparisons"]["fresh"]["full"]["passes"],expected)
