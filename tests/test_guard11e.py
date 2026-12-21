"""Small fixed examples of a joint transfer and its withdrawal."""
from copy import deepcopy
import json
import unittest

from vibeweights.guard11e import probe, restore, seal
from vibeweights.school10 import digest, encode


class GuardTest(unittest.TestCase):
    def setUp(self):
        self.base = dict(shared=[[.2, i/11, -.1, .4] for i in range(4)],
                         heads={k:[.1,-.2,.3,-.4,.5] for k in
                                ("old_a","old_b","new","omitted","switch")})
        self.context = "local-pilot: Ω / displaced"
        self.heads = {"a":([1.,0.,0.,0.,.1], [.25,0.,0.,0.]),
                      "b":([0.,1.,0.,0.,-.1], [0.,-.5,0.,0.])}
        self.history = [dict(a=[1, 0], b=[0, 0]), dict(exchange=[["a","b",0,1]], revoked=[])]
        self.args = (self.base, self.context, 2, self.history)
        self.body, self.receipt = seal(self.base, self.context, 2, self.heads, self.history)

    def test_roundtrip_fresh_lists_and_unchanged_sources(self):
        original = deepcopy((self.args, self.heads))
        heads = restore(*self.args, self.body, self.receipt)
        self.assertEqual(heads, json.loads(encode(self.heads)))
        self.assertEqual(seal(self.base, self.context, 2, heads, self.history),
                         (self.body, self.receipt))
        heads["a"][0][0] = 9.
        del heads["b"]
        self.assertEqual(restore(*self.args, self.body, self.receipt),
                         json.loads(encode(self.heads)))
        self.assertEqual((self.args, self.heads), original)

    def test_stale_replay_across_transfer_revocation_and_confirmation(self):
        for field, update in (("exchange", [["b","a",0,1]]), ("exchange", []),
                              ("revoked", [["a",0]])):
            changed = deepcopy(self.history)
            changed[1][field] = update
            with self.assertRaises(ValueError):
                restore(self.base, self.context, 2, changed, self.body, self.receipt)
            body, receipt = seal(self.base, self.context, 2, self.heads, changed)
            with self.assertRaises(ValueError):
                restore(*self.args, body, receipt)
        confirmed = self.history + [dict(confirmation=True)]
        with self.assertRaises(ValueError):
            restore(self.base, self.context, 3, confirmed, self.body, self.receipt)
        with self.assertRaises(ValueError):
            restore(self.base, self.context, 2, self.history[::-1], self.body, self.receipt)

    def test_external_receipt_protects_plausible_cross_role_substitution(self):
        swapped = dict(a=self.heads["b"], b=self.heads["a"])
        changed, new_stamp = seal(self.base, self.context, 2, swapped, self.history)
        with self.assertRaises(ValueError):
            restore(*self.args, changed, self.receipt)
        # Replacing the trusted receipt as well is outside this host contract.
        self.assertEqual(restore(*self.args, changed, new_stamp), json.loads(encode(swapped)))

    def test_unknown_roles_invalid_context_revision_and_transcript(self):
        for context in ("", "  ", 19, None):
            with self.assertRaises(ValueError):
                seal(self.base, context, 2, self.heads, self.history)
        for roles in (dict(self.heads, c=self.heads["a"]), {"a":self.heads["b"]}):
            with self.assertRaises(ValueError):
                seal(self.base, self.context, 2, roles, self.history)
        for revision, history in ((True,[0]), (1.,[0]), (0,[]), (1,self.history),
                                  (2, tuple(self.history)), (1,[{1:0}]), (1,[set()])):
            with self.assertRaises(ValueError):
                seal(self.base, self.context, revision, self.heads, history)

    def test_nonfinite_inputs_and_valid_receipt_on_invalid_model(self):
        for invalid in (float("inf"), float("-inf"), float("nan")):
            with self.assertRaises(ValueError):
                seal(self.base, self.context, 1, self.heads, [{"x":invalid}])
            damaged = deepcopy(self.base)
            damaged["heads"]["new"][1] = invalid
            with self.assertRaises(ValueError):
                seal(damaged, self.context, 2, self.heads, self.history)
            heads = deepcopy(self.heads)
            heads["a"][1][0] = invalid
            with self.assertRaises(ValueError):
                seal(self.base, self.context, 2, heads, self.history)
            record = json.loads(self.body)
            record[-1][1][1][3] = invalid
            body = json.dumps(record, separators=(",",":"))
            with self.assertRaises(ValueError):
                restore(*self.args, body, digest(body))

    def test_constructor_revalidation_and_canonical_encoding(self):
        record = json.loads(self.body)
        rows = record[-1]
        bad = [record+[None], record[:-1], list(reversed(record)), [*record[:-1],rows[::-1]],
               [*record[:3],2.,*record[4:]], [*record[:-1],[rows[0],["b",[0.]*5,[0.]*4]]]]
        for body in [encode(v) for v in bad] + [self.body+" ", "{", "["*2000]:
            with self.assertRaises(ValueError):
                restore(*self.args, body, digest(body))

    def test_negative_panel_is_read_only_and_requires_valid_baseline(self):
        before = deepcopy(self.args)
        checks = probe(*self.args, self.body, self.receipt)
        self.assertEqual(len(checks), 10)
        self.assertTrue(all(v is True for v in checks.values()))
        self.assertEqual(self.args, before)
        with self.assertRaises(ValueError):
            probe(*self.args, self.body, "wrong-receipt")
