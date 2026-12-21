"""Small fixed PT11D fixtures independent of the measurement panels."""
from copy import deepcopy
from dataclasses import FrozenInstanceError
import json
import sys
import unittest

from vibeweights.binding11d import probe, rebase, restore, seal
from vibeweights.local11c import local
from vibeweights.school10 import digest, encode


class BindingTest(unittest.TestCase):
    def setUp(self):
        self.base = dict(shared=[[.125, -.3, i/10, .1] for i in range(4)],
                         heads={k:[.1, .2, .3, -.4, .5] for k in
                                ("old_a", "old_b", "new", "omitted", "switch")})
        self.heads = {"a":([3., 4., 0., 0., .125], [.12, .23, .34, .45]),
                      "b":([0., 0., -1., 0., -.5], [.1, -.2, .3, -.4])}
        self.parents = {k:digest(["history", k]) for k in self.heads}
        self.body, self.receipt = seal(self.base, "near", 3, self.heads, self.parents)
        self.args = (self.base, "near", 3, self.parents, self.body, self.receipt)

    def test_isolated_immutable_snapshot(self):
        saved = restore(*self.args)
        references = {k:local(self.base, *v) for k,v in self.heads.items()}
        for owner in ("b", "a"):
            view = saved.view(owner, expected_owner=owner)
            self.assertEqual(view, references[owner])
            self.assertEqual(set(view["heads"]), {"switch"})
            view["shared"][0][0] = 100
            view["heads"]["switch"][0] = 200
        self.base["shared"][2][2] = 19
        self.heads["a"][1][0] = 91
        self.parents.clear()
        for owner in references:
            self.assertEqual(saved.view(owner), references[owner])
        with self.assertRaises(FrozenInstanceError):
            saved.shared = ()
        with self.assertRaises(TypeError):
            saved.pairs[1][0][0] = 9

    def test_roles_and_history_binding(self):
        saved = restore(*self.args)
        for owner in ("old_a", "switch", None, 1, [], "A"):
            with self.assertRaises(ValueError):
                saved.view(owner)
        with self.assertRaises(ValueError):
            saved.view("a", expected_owner="b")
        with self.assertRaises(ValueError):
            saved.view("b", expected_owner=None)
        swapped = dict(a=self.parents["b"], b=self.parents["a"])
        with self.assertRaises(ValueError):
            restore(self.base, "near", 3, swapped, self.body, self.receipt)
        other = dict(a=self.heads["b"], b=self.heads["a"])
        other_body, _ = seal(self.base, "near", 3, other, self.parents)
        with self.assertRaises(ValueError):
            restore(self.base, "near", 3, self.parents, other_body, self.receipt)
        with self.assertRaises(ValueError):
            seal(self.base, "near", 3, {"a":self.heads["a"]}, self.parents)

    def test_bad_arguments(self):
        for world, revision, parents in (("elsewhere", 3, self.parents), ("near", True, self.parents),
                                         ("far", -1, self.parents), ("near", 3., self.parents),
                                         ("far", 3, {"a":"0"*64}),
                                         ("near", 3, dict(self.parents, a="X"*64))):
            with self.assertRaises(ValueError):
                seal(self.base, world, revision, self.heads, parents)
        for bad in ([0.]*5, [True]*5, [.1]*4, [1., 0., 0., 0., float("nan")], [10**400]*5):
            with self.assertRaises(ValueError):
                seal(self.base, "near", 3, dict(self.heads, b=(bad, [.1]*4)), self.parents)
        for bad in ([], [False]*4, [float("inf")]*4, "abcd"):
            with self.assertRaises(ValueError):
                seal(self.base, "near", 3, dict(self.heads, a=([1.]*5, bad)), self.parents)

    def test_nonfinite_projection_and_invalid_base(self):
        bad = deepcopy(self.base)
        bad["shared"][0][0] = sys.float_info.max
        overflow = ([1.,0.,0.,0.,0.], [sys.float_info.max]*4)
        with self.assertRaises(ValueError):
            seal(bad, "near", 3, dict(self.heads, a=overflow), self.parents)
        for key in ("omitted", "switch"):
            damaged = deepcopy(self.base)
            del damaged["heads"][key]
            with self.assertRaises(ValueError):
                seal(damaged, "near", 3, self.heads, self.parents)
        bad["heads"]["new"][0] = False
        with self.assertRaises(ValueError):
            seal(bad, "near", 3, self.heads, self.parents)

    def test_reject_malformed_even_with_matching_receipt(self):
        old = json.loads(self.body)
        rows = old[-1]
        variants = [[], {}, old+[None], ["pt11d-v0", *old[1:]], [*old[:3],3.,rows],
                    [*old[:-1], rows[:1]], [*old[:-1], [rows[1], rows[1]]],
                    [*old[:-1], [rows[0], rows[1]+["x"]]]]
        for body in [encode(v) for v in variants] + [self.body+" ", "{", "["*2000]:
            with self.assertRaises(ValueError):
                restore(self.base, "near", 3, self.parents, body, digest(body))

    def test_rebase_requires_current_source_exact_target_and_revision(self):
        later = deepcopy(self.base)
        later["heads"]["old_b"][0] = 0.
        with self.assertRaises(ValueError):
            restore(later, *self.args[1:])
        later["shared"][3][2] = 7.
        valid = digest([self.receipt, digest(later), 4])
        args = (self.base, later, *self.args[1:])
        before = deepcopy(args)
        for mismatch in (None, digest([self.receipt,digest(self.base),4]),
                         digest([self.receipt,digest(later),3]), digest(["x",digest(later),4])):
            with self.assertRaises(ValueError):
                rebase(*args, mismatch)
        body, receipt = rebase(*args, valid)
        self.assertEqual(before, args)
        self.assertNotEqual(self.receipt, receipt)
        self.assertEqual(json.loads(body)[-1], json.loads(self.body)[-1])
        new = restore(later, "near", 4, self.parents, body, receipt)
        for k in self.heads:
            self.assertEqual(new.view(k), local(later, *self.heads[k]))
        with self.assertRaises(ValueError):
            restore(later, "near", 3, self.parents, body, receipt)
        with self.assertRaises(ValueError):
            restore(self.base, "near", 4, self.parents, body, receipt)
        with self.assertRaises(ValueError):
            rebase(later, self.base, "near", 4, self.parents, body, receipt, valid)

    def test_probe_runs_all_controls_without_input_changes(self):
        before = deepcopy(self.args)
        outcomes = probe(*self.args)
        self.assertEqual(len(outcomes), 10)
        self.assertTrue(all(v is True for v in outcomes.values()))
        self.assertEqual(before, self.args)
        with self.assertRaises(ValueError):
            probe(*self.args[:-1], "invalid")
