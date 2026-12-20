"""PT05 regression, isolation, replay and corruption checks."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

from vibeweights.lesson_de import Lesson
from vibeweights.lesson_weights import Expert, canonical
from vibeweights.link_chat import Classroom, UNKNOWN
from vibeweights.link_de import parse
from vibeweights.link_weights import KINDS, LIMIT, Links

ROOT = Path(__file__).resolve().parents[1]
LINES = (
    "In Nord trägt Paket Mira das Zeichen Stern.",
    "In Nord hat Paket Mira die Farbe Rot.",
    "In Nord führt Stern im Standardversand nach Berlin.",
    "In Nord führt Stern im Expressversand nach Köln.",
    "In Nord führt Rot im Standardversand nach Bonn.",
    "In Nord führt Rot im Expressversand nach Mainz.",
    "In Nord hat Paket Anna die Farbe Blau.",
    "In Nord führt Blau im Expressversand nach Kiel.",
)
DEMO = "Beispiel: In Nord geht Paket Mira nach Mainz."
ASK = "Wohin geht Paket Anna in Nord?"


def teach(chat, sentence):
    proposal = chat.reply(sentence)
    if not proposal.endswith("Ja/Nein"):
        raise ValueError(proposal)
    return chat.reply("Ja")


class Tests(unittest.TestCase):
    def setUp(self):
        self.chat = Classroom()
        for line in LINES:
            self.assertEqual(teach(self.chat, line), "Gelernt.")

    def test_partial_teacher_is_not_negative_evidence(self):
        chat = self.chat
        self.assertEqual(chat.reply(ASK), UNKNOWN)
        teach(chat, DEMO)
        self.assertEqual(chat.reply(ASK), "Kiel")
        self.assertEqual(teach(chat, "Vergiss das Zeichen von Paket Mira in Nord."), "Widerrufen.")
        self.assertEqual(chat.reply(ASK), UNKNOWN)
        self.assertIn("fehlen", chat.reply("Erkläre: " + ASK))
        teach(chat, LINES[0])
        self.assertEqual(chat.reply(ASK), "Kiel")
        teach(chat, "In Nord führt Stern im Standardversand nach Mainz.")
        self.assertEqual(chat.reply(ASK), UNKNOWN)
        self.assertIn("2 Wege", chat.reply("Erkläre: " + ASK))
        teach(chat, LINES[2])
        self.assertIn("Kiel", chat.reply("Erkläre: " + ASK))
        teach(chat, "Vergiss die Farbe von Paket Anna in Nord.")
        self.assertEqual(chat.reply(ASK), UNKNOWN)
        self.assertIn("Farbe", chat.reply("Erkläre: " + ASK))

    def test_inference_does_not_consult_teachers(self):
        teach(self.chat, DEMO)
        frozen = Links.loads(self.chat.model.dumps())
        old = Expert._read
        calls = []

        def observe(bank, address):
            calls.append((next(k for k, b in zip(KINDS, frozen.banks) if b is bank), address[2]))
            return old(bank, address)

        with patch.object(Expert, "_read", observe):
            self.assertEqual(frozen.answer(parse(ASK)), "Kiel")
        self.assertEqual(calls, [("color", "Anna"), ("express", "Blau")])

    def test_no_update(self):
        chat = self.chat
        original = chat.model.dumps()
        self.assertIn("Ja/Nein", chat.reply(DEMO))
        self.assertIn("zuerst", chat.reply("In Nord hat Paket Anna die Farbe Gelb."))
        self.assertEqual(chat.reply("Nein"), "Verworfen.")
        for invalid in ("Ja", "Abbruch", "In Nord hat Paket Anna nicht die Farbe Blau.",
                        "Erkläre: " + DEMO, "Vergiss das Zeichen von Paket Ella in Nord."):
            chat.reply(invalid)
            self.assertIsNone(chat.pending)
        self.assertEqual(original, chat.model.dumps())
        frozen = Classroom(chat.model, frozen=True)
        self.assertIn("nur Fragen", frozen.reply(DEMO))
        self.assertIsNone(frozen.pending)

    def test_recomputed_digest_does_not_hide_wrong_projection(self):
        teach(self.chat, DEMO)
        raw = self.chat.model.dumps()
        self.assertEqual(Links.loads(raw).dumps(), raw)
        for action in ("modify", "delete", "format"):
            data = json.loads(raw)
            body = data["model"]
            if action == "modify":
                body["selectors"]["journey"]["weights"][-1][0] -= 1
            elif action == "delete":
                del body["selectors"]
            else:
                body["format"] = "newer"
            data["sha256"] = sha256(canonical(body)).hexdigest()
            with self.assertRaises(ValueError):
                Links.loads(canonical(data) + b"\n")
        for invalid in (b"{}", raw[:-1], raw + raw, b"x" * (LIMIT + 1), Expert().dumps()):
            with self.assertRaises(ValueError):
                Links.loads(invalid)

    def test_domain_and_role_contract(self):
        model = self.chat.model
        for invalid in (Lesson("teach", "Nord", "journey", "Mira", "Mainz"),
                        Lesson("example", "Nord", "sign", "Mira", "Mainz"),
                        Lesson("teach", "Nord", "unknown", "Mira", "Zwei"),
                        Lesson("withdraw", "Nord", "sign", "Mira", "Mainz")):
            with self.assertRaises(ValueError):
                model.revise(invalid)
        with self.assertRaises(ValueError):
            model.answer(parse(DEMO))

    def test_capacity_is_per_bank_and_reusable(self):
        chat = Classroom()
        names = ["Name" + chr(97 + i // 26) + chr(97 + i % 26) for i in range(65)]
        for name in names[:-1]:
            teach(chat, f"In Nord hat Paket {name} die Farbe Rot.")
        old = chat.model.dumps()
        last = f"In Nord hat Paket {names[-1]} die Farbe Grün."
        with self.assertRaisesRegex(ValueError, "64"):
            chat.reply(last)
        self.assertIsNone(chat.pending)
        self.assertEqual(old, chat.model.dumps())
        teach(chat, LINES[0])
        teach(chat, f"Vergiss die Farbe von Paket {names[1]} in Nord.")
        teach(chat, last)
        fresh = Classroom(Links.loads(chat.model.dumps()))
        for i, name in enumerate(names):
            self.assertEqual(fresh.reply(f"Welche Farbe hat Paket {name} in Nord?"),
                             UNKNOWN if i == 1 else "Grün" if i == 64 else "Rot")
        self.assertEqual(fresh.reply("Welches Zeichen trägt Paket Mira in Nord?"), "Stern")

    def test_archived_observations(self):
        for command, report in (("trial_links05", "first"), ("cross_links05", "cross")):
            with self.subTest(command=command):
                output = subprocess.check_output(
                    [sys.executable, str(ROOT / "scripts" / (command + ".py"))], timeout=180)
                expected = ROOT / "docs/evidence/pt05" / (report + ".json")
                self.assertEqual(json.loads(output), json.loads(expected.read_bytes()))
