"""Private, shared and linear PT11D comparison arms."""
from copy import deepcopy
import json
import math
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

from vibeweights.school10 import digest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
try:
    import controls11d as lab
    from core11c import pools
    from inquiry11c import choose
    import trial_rates07 as net
finally:
    sys.path.pop(0)


def teacher(owner, i, x):
    return int(x[0] > x[1] if owner == "a" else x[1] > x[2])


class ControlsTest(unittest.TestCase):
    def setUp(self):
        self.base = net.initial(1931)
        self.base["heads"]["switch"] = [.8, -.3, .2, .5, .1]
        self.heads = {k:(self.base["heads"]["switch"], [0.]*4) for k in ("a","b")}
        self.groups = [dict(a=a,b=b) for a,b in zip(pools(1932), pools(1933), strict=True)]
        self.args = (self.base, self.heads, self.groups)

    def test_equal_supervision_serialization_and_later_core(self):
        initial = digest(self.args)
        for mode in lab.MODES:
            calls = []
            def record(k,i,x):
                self.assertEqual(self.groups[len(calls)//16][k][i], x)
                calls.append((k,i))
                return teacher(k,i,x)
            state, log = lab.train(*self.args, mode, record)
            self.assertEqual(len(calls), 384)
            self.assertEqual(log["updates"], 384)
            self.assertEqual(log["forwards"], 2688 if mode == "linear_gated" else 1536)
            self.assertEqual(initial, digest(self.args))
            self.assertEqual(json.loads(json.dumps(state)), state)
            x = self.groups[0]["a"][3]
            later = dict(shared=[[0.]*4 for _ in range(4)])
            linked = lab.predict(later,state,"a",x) != lab.predict(self.base,state,"a",x)
            self.assertEqual(linked, mode not in ("full","shared"))

    def test_private_full_matches_separate_sgd(self):
        state, log = lab.train(*self.args, "full", teacher)
        ids = [{} for _ in self.groups]
        for k in lab.OWNERS:
            model = deepcopy(self.base)
            for n, group in enumerate(self.groups):
                ids[n][k] = choose(model,group[k],"uncertain")
                for i in ids[n][k]:
                    x = group[k][i]
                    net.step(model, "switch", (x, teacher(k,i,x)), 1., 1.)
            self.assertEqual(state["private"][k], model["shared"])
            self.assertEqual(state["heads"][k], model["heads"]["switch"])
        self.assertEqual(log["selections"], digest(ids))

    def test_shared_preselects_then_alternates(self):
        model = dict(shared=deepcopy(self.base["shared"]),
                     heads={k:list(self.heads[k][0]) for k in lab.OWNERS})
        for n, group in enumerate(self.groups):
            ids = {k:choose(dict(shared=model["shared"], heads={"switch":model["heads"][k]}),
                            group[k], "uncertain") for k in lab.OWNERS}
            for j in range(8):
                for k in ("ba" if n%2 else "ab"):
                    i = ids[k][j]
                    x = group[k][i]
                    net.step(model,k,(x,teacher(k,i,x)),.1,1.)
        state, _ = lab.train(*self.args, "shared", teacher)
        self.assertEqual(state["heads"], model["heads"])
        self.assertEqual(state["shared"], model["shared"])

    def test_simultaneous_raw_and_hidden_gradients(self):
        state = lab._initial(self.base, self.heads, "linear")
        state["linear"]["a"] = [1.,0.,0.,.1]
        x = (.7,.9,.4,1.)
        h, _ = net.forward(self.base,"switch",x)
        h.append(1.)
        z = sum(w*v for w,v in zip(state["heads"]["a"],h)) + .8
        delta = .08*(1-1/(1+math.exp(-z)))
        old = deepcopy(state)
        lab._update(self.base, state,"a",x,1)
        for field, values in (("linear",x),("heads",h)):
            for j,v in enumerate(values):
                self.assertAlmostEqual(state[field]["a"][j],old[field]["a"][j]+delta*v)
            self.assertEqual(state[field]["b"], old[field]["b"])

    def test_gate_uses_both_pre_round_heads_and_selected_labels(self):
        self.heads["a"] = ([0.,0.,0.,0.,.1],[0.]*4)
        self.heads["b"] = ([0.,0.,0.,0.,1.],[0.]*4)
        def force(owner,i,x):
            return int(owner == "b")
        with patch.object(lab, "_read", wraps=lab._read) as read:
            _, log = lab.train(*self.args, "linear_gated", force)
        self.assertEqual(read.call_count, 2688+384)
        self.assertEqual(log["picks"]["a"][0], -1)
        self.assertEqual(log["picks"]["b"][0], 0)
        self.assertTrue(all(len(picks)==24 for picks in log["picks"].values()))

    def test_reject_duplicate_pool_bad_labels_and_nonzero_offset(self):
        with self.assertRaises(ValueError):
            lab.train(*self.args, "full", lambda *args: True)
        with self.assertRaises(ValueError):
            lab.train(*self.args, "linear", lambda *args: 2)
        self.groups[-1]["b"] = self.groups[0]["a"]
        with self.assertRaises(ValueError):
            lab.train(*self.args, "shared", teacher)
        self.heads["a"][1][0] = .01
        with self.assertRaises(ValueError):
            lab._initial(self.base, self.heads, "linear")
