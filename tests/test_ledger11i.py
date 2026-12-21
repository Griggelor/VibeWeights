"""Private PT11I archives survive transport and reject stale or invalid input."""
from copy import deepcopy
import json
import unittest

from vibeweights.ledger11i import restore, seal
from vibeweights.school10 import digest, encode


class LedgerTest(unittest.TestCase):
    def setUp(self):
        self.base = dict(shared=[[.2, i/11, -.1, .4] for i in range(4)],
                         heads={k: [.1, -.2, .3, -.4, .5] for k in
                                ("old_a", "old_b", "new", "omitted", "switch")})
        self.context = "dritte Klasse / Ω"
        self.roles = ("b", "a", "noch ein Kopf")
        self.events = [{o: dict(checks={"new": (.3, .2)}, tried=[True, None, i])
                        for o in self.roles} for i in range(2)]
        pair = ([1, 0, 0, 0, .1], [0, 0, -.2, 0])
        units = (((0, -1, 0, 1), .2, -.1), ((.2, 0, 0, 1), 1, 0))
        self.states = [{o: (f"{o}/{i}", pair, units[:i]) for o in self.roles}
                       for i in range(3)]
        self.args = (self.base, self.context, 2)
        self.body, self.receipt = seal(self.base, self.context, self.events, self.states)

    def test_roundtrip_normalizes_and_detaches_all_snapshots(self):
        before = deepcopy((self.base, self.events, self.states))
        wire = json.loads(json.dumps([self.body, self.receipt]))
        events, states = restore(*self.args, *wire)
        self.assertEqual(events, json.loads(encode(self.events)))
        self.assertEqual(states, self.states)
        self.assertEqual(seal(self.base, self.context, events, states), tuple(wire))
        _, (head, offset), units = states[2]["a"]
        center, width, weight = units[-1]
        self.assertTrue(all(type(v) is float for v in [*head, *offset, *center, width, weight]))
        head[0] = 9.
        events[0]["a"]["checks"]["new"].clear()
        self.assertEqual(states[2]["b"], self.states[2]["b"])
        self.assertEqual(states[1]["a"], self.states[1]["a"])
        self.assertEqual(restore(*self.args, *wire)[1], self.states)
        self.assertEqual((self.base, self.events, self.states), before)

    def test_one_role_no_rounds_or_many(self):
        for revision in (0, 31):
            history = [{"solo": {"invented": [i]}} for i in range(revision)]
            archive = [{"solo": self.states[0]["a"]}] * (revision + 1)
            wire = seal(self.base, self.context, history, archive)
            self.assertEqual(restore(self.base, self.context, revision, *wire), (history, archive))

    def test_parent_context_and_host_revision_are_external(self):
        for row in [*self.base["shared"], *self.base["heads"].values()]:
            saved = row[0]
            row[0] += .01
            with self.assertRaises(ValueError):
                restore(*self.args, self.body, self.receipt)
            row[0] = saved
        self.assertEqual(restore(*self.args, self.body, self.receipt)[1], self.states)
        for context, revision in (("anders", 2), ("", 2), (self.context, 1),
                                  (self.context, 2.), (self.context, True)):
            with self.assertRaises(ValueError):
                restore(self.base, context, revision, self.body, self.receipt)

    def test_receipt_binds_history_and_inactive_states(self):
        for change in ("checks", "swap", "radial", "offset", "specialist"):
            record = json.loads(self.body)
            events, states = record[-2:]
            if change == "checks":
                events[0]["a"]["checks"]["new"].reverse()
            elif change == "swap":
                states[0]["a"], states[0]["b"] = states[0]["b"], states[0]["a"]
            elif change == "radial":
                states[1]["a"][2][0][2] = .45
            elif change == "offset":
                states[0]["a"][1][1][0] = .23
            else:
                states[1]["a"][0] = "unknown"
            body, stamp = seal(self.base, self.context, events, states)
            with self.assertRaises(ValueError):
                restore(*self.args, body, self.receipt)
            with self.assertRaises(ValueError):
                restore(*self.args, self.body, stamp)

    def test_revalidate_even_with_recomputed_receipt(self):
        record = json.loads(self.body)
        row = record[-1][1]["a"]
        bad_rows = [[], [" ", *row[1:]], ["id", [[0]*5, [0]*4], []],
                    ["id", [[1]*5, [False]*4], []], [*row[:2], row[2]*2]]
        for center, width, weight in (([1, 0, 0, 1], 1, .2), ([0, 0, 0, 0], 1, .2),
                                      ([0, 0, 0, 1], 0, .2), ([0, 0, 0, 1], 1, True),
                                      ([0, 0, 0, 1], 1, float("inf"))):
            bad_rows.append([*row[:2], [[center, width, weight]]])
        for bad in bad_rows:
            record[-1][1]["a"] = bad
            body = json.dumps(record, sort_keys=True, separators=(",", ":"))
            with self.assertRaises(ValueError):
                restore(*self.args, body, digest(body))

    def test_canonical_shape_and_consistent_roles(self):
        record = json.loads(self.body)
        events, states = record[-2:]
        bad = [record[:-1], ["wrong", *record[1:]], [*record[:3], 2., events, states],
               [*record[:5], states[1:]], [*record[:5], [states[0], {}, states[2]]],
               [*record[:4], [dict(events[0], a=[]), events[1]], states],
               [*record[:4], [events[0], {"a": {}}], states]]
        duplicate = self.body.replace('"a":', '"a":{},"a":', 1)
        for body in [encode(v) for v in bad] + [duplicate, self.body + " ", "{", "["*2000]:
            with self.assertRaises(ValueError):
                restore(*self.args, body, digest(body))

    def test_no_lossy_serialization(self):
        cycle = []
        cycle.append(cycle)
        for bad in (cycle, object(), {1: "int"}, float("nan"), float("-inf"), "\ud800"):
            self.events[0]["a"]["extension"] = [bad]
            with self.assertRaises(ValueError):
                seal(self.base, self.context, self.events, self.states)
        for state in ({}, {" ": self.states[0]["b"]}, {1: self.states[0]["b"]}):
            with self.assertRaises(ValueError):
                seal(self.base, self.context, [], [state])
