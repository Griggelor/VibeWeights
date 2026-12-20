from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
import random
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from vibeweights.lesson_chat import Classroom, main
from vibeweights.lesson_de import parse, Lesson
from vibeweights.lesson_weights import Expert, canonical, WIDTH, CODES, _dot


class ExpertTest(unittest.TestCase):
    def test_numeric_ablation_and_order(self):
        lessons = ["In Nord trägt Paket Mira das Zeichen Stern.",
                   "In Nord gehen Pakete mit Stern nach Berlin.",
                   "In Süd trägt Paket Mira das Zeichen Kreis.",
                   "In Süd gehen Pakete mit Kreis nach Bonn."]
        q = parse("Wohin geht Paket Mira in Nord?")
        for order in (lessons, reversed(lessons)):
            m = Expert()
            for s in order:
                m = m.revise(parse(s))
            self.assertEqual(m.answer(q), "Berlin")
            blank = replace(m, weights=tuple((0,) * WIDTH for _ in m.weights))
            self.assertIsNone(blank.answer(q))
            corrected = m.revise(parse("In Nord gehen Pakete mit Stern nach Köln."))
            self.assertEqual(corrected.answer(q), "Köln")
            self.assertEqual(m.answer(q), "Berlin")
            self.assertNotIn("Berlin", corrected.labels)
            self.assertEqual(corrected.answer(parse("Wohin geht Paket Mira in Süd?")), "Bonn")
            self.assertEqual(Expert.loads(corrected.dumps()), corrected)
            with self.assertRaises(ValueError):
                m.revise(replace(q, action="teach", value="Berlin"))

    def test_updates_vs_dictionary_oracle(self):
        rng = random.Random(420)
        keys = ["Name" + chr(97 + i // 26) + chr(97 + i % 26) for i in range(65)]
        values = ["Mond", "Stern", "Kreis", "Blüte"]
        model, oracle = Expert(), {}
        for key in keys[:64]:
            oracle[key] = rng.choice(values)
            model = model.revise(Lesson("teach", "Süd", "sign", key, oracle[key]))
        with self.assertRaises(ValueError):
            model.revise(Lesson("teach", "Süd", "sign", keys[64], "Kreis"))
        for step in range(256):
            key = rng.choice(keys)
            if key in oracle and rng.random() < 0.4:
                oracle.pop(key)
                model = model.revise(Lesson("withdraw", "Süd", "sign", key))
            elif key in oracle or len(oracle) < WIDTH:
                oracle[key] = rng.choice(values)
                model = model.revise(Lesson("teach", "Süd", "sign", key, oracle[key]))
            if step % 32 == 0:
                model = Expert.loads(model.dumps())
            for name in keys:
                self.assertEqual(model.answer(Lesson("ask", "Süd", "sign", name)), oracle.get(name))
        self.assertTrue(all(_dot(x, y) == (WIDTH if i == j else 0)
                            for i, x in enumerate(CODES) for j, y in enumerate(CODES)))

    def test_tampering_with_and_without_recomputed_digest(self):
        model = Expert().revise(parse("In Nord trägt Paket Mira das Zeichen Stern."))
        raw = model.dumps()
        with self.assertRaises(ValueError):
            Expert.loads(raw.replace(b"Mira", b"Lena"))
        obj = json.loads(raw)["model"]
        obj["weights"][0][5] -= 1
        with self.assertRaises(ValueError):
            Expert.loads(canonical(dict(model=obj, sha256=sha256(canonical(obj)).hexdigest())) + b"\n")

    def test_confirmation_and_rejection(self):
        c = Classroom()
        q = "Welches Zeichen trägt Paket Mira in Nord?"
        initial = c.model.dumps()
        c.reply("In Nord trägt Paket Mira das Zeichen Stern.")
        c.reply(q)
        self.assertEqual(initial, c.model.dumps())
        c.reply("Abbruch")
        self.assertEqual(c.reply(q), "Unbekannt.")
        c.reply("In Nord trägt Paket Mira das Zeichen Stern.")
        c.reply("Ja")
        old = c.model.dumps()
        c.reply("In Nord trägt Paket Mira nicht das Zeichen Stern.")
        c.reply("Ja")
        self.assertEqual(c.model.dumps(), old)
        c.reply("Vergiss das Zeichen von Paket Mira in Nord.")
        c.reply("Ja")
        self.assertEqual(c.model, Expert())
        self.assertEqual(c.reply(q), "Unbekannt.")

    def test_save_resume_no_overwrite(self):
        with TemporaryDirectory() as td:
            a, b = [Path(td) / name for name in ("one", "two")]
            with patch("builtins.input", side_effect=["In Nord trägt Paket Mira das Zeichen Stern.", "Ja", "Ende"]), patch("builtins.print"):
                main(["--save", str(a)])
            original = a.read_bytes()
            with patch("builtins.input", side_effect=["In Nord gehen Pakete mit Stern nach Bonn.", "Ja", "Ende"]), patch("builtins.print"):
                main(["--resume", str(a), "--save", str(b)])
            self.assertEqual(original, a.read_bytes())
            self.assertEqual(Expert.loads(b.read_bytes()).answer(parse("Wohin geht Paket Mira in Nord?")), "Bonn")
            with self.assertRaises(SystemExit), patch("sys.stderr"):
                main(["--save", str(a)])
