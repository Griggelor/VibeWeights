import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
from dialogue07 import cases, SCENES
from probe_dialogue07 import QWEN


class Conversation(unittest.TestCase):
    def test_scope_and_order(self):
        rows = cases()
        self.assertEqual(len(rows), 18)
        for s in SCENES:
            r = {x["kind"]: x["messages"] for x in rows if x["scene"] == s["name"]}
            self.assertEqual(len(r), 9)
            for history in r.values():
                self.assertEqual([x["role"] for x in history], ["user", "assistant"]*(len(history)//2)+["user"])
            self.assertEqual(r["counter"][0]["content"],
                             r["original"][0]["content"].replace(s["old"], s["counter"]))
            self.assertEqual(r["correction"][:-1], r["withdrawal"][:-3])
            self.assertEqual(r["retention"][:-1], r["withdrawal"][:-1])
            self.assertEqual(r["correction"][-1], r["withdrawal"][-1])
            self.assertNotEqual(r["counter"], r["original"])

    def test_pins(self):
        self.assertRegex(QWEN["revision"], r"^[0-9a-f]{40}$")
        self.assertEqual(len(QWEN["weights"]), 3)
        for digest in QWEN["weights"].values():
            self.assertRegex(digest, r"^[0-9a-f]{64}$")
