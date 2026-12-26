"""Public historical diagnostics only. No holdout prompts or training data."""
import json
import unittest
from unittest.mock import patch

from vibeweights.access11bc import diagnose, display, strip_style
from vibeweights.compiler11bb import arguments, measurement, note, point
import audit11bc


class TestEnvelope(unittest.TestCase):
    def test_composed_envelopes(self):
        cue = "X −0,5 rad | +0.125"
        for front in ("Bitte antworte als JSON.", "Respond in JSON:", "Output format: JSON.",
                      "Please reply as JSON!", "Antworte bitte nur als JSON."):
            for prompt in [f"{front}\tQuestion: {cue}", f"Frage: {cue}\n{front.rstrip(':')}"]:
                self.assertEqual(strip_style(prompt), (cue, "json"))
        self.assertEqual(strip_style(f"Answer briefly. {cue}"), (cue, "brief"))
        self.assertEqual(strip_style(f"  {cue}  "), (cue, "plain"))
        self.assertEqual(strip_style(f"Please verify the inputs carefully. {cue}"), (cue, "plain"))

    def test_literal_subjects(self):
        for cue in ('„Antworte als JSON.“ übersetzen', "Was bedeutet JSON?",
                    "JSON in XML umwandeln", "Answer in JSON schema notation?",
                    "Wie lese ich die Angabe „Antworte kurz.“?", "X nicht Y +1°",
                    "Do not answer in JSON because I want XML.", "Answer in JSON.5 rad",
                    "Never answer in JSON.", "Do not answer in JSON.", "Extract the answer in JSON."):
            self.assertEqual(strip_style(cue), (cue, "plain"))
        for bad in (None, "", "  ", "Answer in JSON.", "x" * 501):
            with self.assertRaises(ValueError):
                strip_style(bad)

    def test_output_roundtrip(self):
        for v in ("Y oder Z?\n\"x\"", -0.0, -0.0123456789012345):
            for style in ("plain", "brief", "json"):
                rendered = display(v, style)
                self.assertIs(diagnose(value=v, rendered=rendered, style=style)["output"], True)
                if style == "json":
                    self.assertEqual(json.loads(rendered), {"answer": v})
        for bad in ('{"answer":true}', '{"answer":1.0,"answer":1.0}', '{"answer":"1.0"}',
                    '{"answer":1.1}', '{"answer":1.0,"extra":false}', '1.0', 'garbage'):
            self.assertIs(diagnose(value=1., style="json", rendered=bad)["output"], False)
        for value in (float("nan"), float("inf"), True):
            with self.assertRaises(ValueError):
                display(value, "json")

    def test_missing_is_unknown(self):
        self.assertEqual(diagnose(found=True, value=0.),
                         dict(found=True, direct=None, activated=None, decision=None, output=None))
        with self.assertRaises(TypeError):
            diagnose(activated=1)


class TestReplay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = audit11bc.run()

    def test_reference(self):
        d = self.report
        self.assertEqual(len(d["cases"]), 84)
        self.assertEqual(d["direct"], 72)
        self.assertAlmostEqual(d["max_error"], .012114692, places=8)
        self.assertEqual(len(d["shifted_numeric_hits"]), 6)
        self.assertEqual(d["foreign_accepted"], [77, 83])
        for r in d["cases"][72:]:
            self.assertTrue(all(r[k] is None for k in ("direct", "found", "activated", "output")))
        self.assertEqual(sum(r["activated"] is True for r in d["cases"]), 35)
        self.assertEqual(len(d["separated"]), 8)
        for key in ("json_before", "json_after"):
            self.assertEqual(d["losses"][key], dict(changed=[1, 31, 35, 53, 69],
                             found=[1, 31, 35, 69], answers=[20, 50, 65, 67]))
            self.assertEqual((d["bb"][key]["found"], d["bb"][key]["correct"]), (56, 31))
        for row in d["separated"].values():
            self.assertEqual(row, dict(found=60, correct=35, wrong=0, found_ask=25, preserved=35))

    def test_distinct_faults(self):
        a, b = [self.report["faults"][k] for k in ("activated", "output")]
        self.assertTrue(a["found"] and a["output"] and b["found"] and b["activated"])
        self.assertIs(a["activated"], False)
        self.assertIs(b["output"], False)

    def test_observe_real_read(self):
        child, lesson, cases, _ = audit11bc._inputs()
        # A weight lookup in a different branch must override the intended slot.
        before, after = int(next(iter(child.skills))), int(next(iter(lesson["additional"])))
        with patch.object(audit11bc, "point", lambda ext, slot, a, b, c: point(ext, after, a, b, c)):
            active, _ = audit11bc._execute(child, lesson, before, cases[0][2])
            self.assertEqual(active, after)
        with patch.object(audit11bc, "point", return_value=.5):
            self.assertIsNone(audit11bc._execute(child, lesson, before, cases[0][2])[0])

    def test_material_changes(self):
        child, lesson, _, _ = audit11bc._inputs()
        def measure(cue):
            text, _ = strip_style(f"Reply in JSON. {cue}")
            return measurement(note(text, lesson["reader"]), [.6, -.2, 0.])
        for cue, expected in (("X Plus 10 %", .74), ("X Minus 10 %", .26), ("Y Plus 10 %", .42)):
            self.assertAlmostEqual(measure(cue), expected)
        with self.assertRaises(ValueError):
            measure("X Plus 10 rad")

        def angle(cue):
            text, _ = strip_style(f"{cue} Antworte kurz.")
            a, unit = text.split()
            x, y = arguments([float(a), 0.], "angles", unit)
            return point(lesson, 38, x, y, child)
        self.assertGreater(angle("0.5 pi") - angle("-0.5 pi"), .9)
        self.assertGreater(angle("0.5 pi") - angle("0.5 rad"), .2)


if __name__ == "__main__":
    unittest.main()
