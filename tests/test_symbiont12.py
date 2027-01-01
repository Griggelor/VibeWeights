from hashlib import sha256
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
from unittest import TestCase

from vibeweights import symbiont12 as student


FACTS = (
    ("capital", "South Korea", "Seoul"),
    ("capital", "Iceland", "Reykjavík"),
    ("symbol", "iron", "Fe"),
    ("german", "iron", "Eisen"),
    ("german", "key", "Schlüssel"),
    ("german", "unusual", "\x00Aß🤖e\u0301\n"),
)


def reseal(body):
    return bytes(body) + sha256(body).digest()


class Student(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.packet = student.train(FACTS)

    def test_exact_bytes_and_distinct_domains(self):
        for domain, subject, expected in FACTS:
            with self.subTest(subject=subject, domain=domain):
                result, confidence = student.predict_with_confidence(
                    self.packet, domain.upper(), subject.swapcase())
                self.assertEqual(result, expected)
                self.assertGreaterEqual(confidence, 0.9)
                self.assertLessEqual(confidence, 1)
        self.assertEqual(student.predict(self.packet, "capital", " South\t KOREA "), "Seoul")

    def test_abstention_and_empty_baseline(self):
        empty = student.train([])
        self.assertEqual(student.stats(empty)["parameters"], 0)
        self.assertIsNone(student.predict(empty, "symbol", "iron"))
        for key in [("symbol", "irons"), ("capital", "iron"), ("german", "Iceland"),
                    ("german", "keyhole"), ("unknown", "key"), ("symbol", "")]:
            value, score = student.predict_with_confidence(self.packet, *key)
            self.assertIsNone(value)
            self.assertTrue(0 <= score < 0.9)

    def test_canonical_fit_order_and_conflicts(self):
        reordered = [*reversed(FACTS), ("symbol", " Iron ", "Fe")]
        self.assertEqual(self.packet, student.train(iter(reordered)))
        for invalid in [("symbol", "IRON", "Xe"), ("other", "x", "X"),
                        ("german", "  ", "word"), ("capital", 1, "X"), "xyz",
                        ("symbol", "test", b"bytes"), ("german", "test", "")]:
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                student.train([*FACTS, invalid])

    def test_growth_removal_and_counterfactual(self):
        # The same input can learn a different arbitrary answer from changed teaching.
        key = ("capital", "South Korea")
        other = student.train([(*key, "Zürich"), *FACTS[1:]])
        reduced = student.train(FACTS[1:])
        self.assertEqual(student.predict(other, *key), "Zürich")
        self.assertEqual(student.predict(self.packet, *key), "Seoul")
        self.assertIsNone(student.predict(reduced, *key))
        for domain, subject, answer in FACTS[1:]:
            for model in (reduced, other, self.packet):
                self.assertEqual(student.predict(model, domain, subject), answer)
        self.assertLess(student.stats(reduced)["parameters"], student.stats(other)["parameters"])

    def test_similar_keys_and_package_budget(self):
        rows = [("german", f"object-{i:03d}", f"Übungsobjekt-{i:03d}") for i in range(180)]
        packet = student.train(rows)
        info = student.stats(packet)
        self.assertEqual(info["examples"], len(rows))
        self.assertEqual(info["max_answer_bytes"], len(rows[-1][2].encode()))
        self.assertEqual(len(packet), info["parameters"] * 2 + 12 + 32)
        self.assertLess(len(packet), 4_000_000)
        for domain, subject, answer in rows:
            self.assertEqual(student.predict(packet, domain, subject), answer)
            self.assertIsNone(student.predict(packet, domain, subject + "x"))
        self.assertNotIn(rows[-1][1].encode(), packet)
        self.assertNotIn(rows[-1][2].encode(), packet)

    def test_damaged_packet_rejected_including_unrecognized_question(self):
        packet = self.packet
        mutated = bytearray(packet)
        mutated[2048] ^= 128
        wrong_sizes = struct.pack("<4sII", b"VW12", 0xFFFFFFFF, 1)
        for invalid in [b"", packet[:-1], packet + b"x", bytes(mutated), bytearray(packet),
                        reseal(b"VW13" + packet[4:-32]), reseal(packet[:-33]),
                        reseal(wrong_sizes + packet[12:-32])]:
            with self.assertRaises(ValueError):
                student.stats(invalid)
            with self.assertRaises(ValueError):
                student.ask(invalid, "unsupported")

    def test_weight_ablation_and_broken_stop_or_utf8(self):
        # Recompute the checksum deliberately so these tests exercise inference.
        packet = student.train([("symbol", "hydrogen", "H")])
        zero = reseal(packet[:12] + bytes(len(packet) - 44))
        self.assertIsNone(student.predict(zero, "symbol", "hydrogen"))
        # In a one-byte model the stop column at step two predicts +1.
        # Overwrite all first-byte bits with it to force invalid UTF-8 (0xFF).
        for change in ("invalid utf8", "missing stop", "weak bit", "empty answer"):
            body = bytearray(packet[:-32])
            row = struct.Struct("<34h")  # 16 novelty outputs + 2 * (stop + 8 bits)
            for offset in range(12, len(body), row.size):
                cols = list(row.unpack_from(body, offset))
                if change == "invalid utf8":
                    cols[17:25] = [cols[25]] * 8
                elif change == "missing stop":
                    cols[25:] = [cols[16]] * 9
                elif change == "weak bit":
                    cols[20] = 0
                else:
                    cols[16] = cols[25]
                row.pack_into(body, offset, *cols)
            with self.subTest(change=change):
                self.assertIsNone(student.predict(reseal(body), "symbol", "hydrogen"))

    def test_limited_question_forms(self):
        for query, domain, subject, answer in [
            ("Wie heißt die Hauptstadt von Iceland?", "capital", "iceland", "Reykjavík"),
            ("What is the capital of South Korea?", "capital", "south korea", "Seoul"),
            ("Chemical symbol for iron", "symbol", "iron", "Fe"),
            ("Wie lautet das chemische Symbol für iron?", "symbol", "iron", "Fe"),
            ("Was heißt key auf Deutsch?", "german", "key", "Schlüssel"),
            ("How do you say iron in German?", "german", "iron", "Eisen"),
            ("Translate iron into German", "german", "iron", "Eisen"),
        ]:
            with self.subTest(query=query):
                self.assertEqual(student.parse_query(query), (domain, subject))
                self.assertEqual(student.ask(self.packet, query), answer)
        self.assertIsNone(student.parse_query("What else do you know?"))
        self.assertIsNone(student.ask(self.packet, "Capital of Iceland? Symbol of iron?"))
        self.assertIsNone(student.ask(self.packet, "Capital of Atlantis?"))

    def test_isolated_cli_only_source_and_weights(self):
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work)
            reader = folder / "reader.py"
            reader.write_bytes(Path(student.__file__).read_bytes())
            model = folder / "model.bin"
            model.write_bytes(self.packet)

            def run(*args):
                return subprocess.run(
                    [sys.executable, "-I", "-S", "-B", "-W", "error", reader.name,
                     model.name, *args], cwd=folder, capture_output=True, timeout=15)

            for args, result in [(("german", "key"), "Schlüssel"),
                                 (("Capital of Iceland?",), "Reykjavík"),
                                 (("symbol", "unknown"), "?")]:
                proc = run(*args)
                self.assertEqual((proc.returncode, proc.stderr), (0, b""))
                self.assertEqual(proc.stdout, (result + "\n").encode())
            model.write_bytes(self.packet[:-8])
            proc = run("german", "key")
            self.assertEqual((proc.returncode, proc.stdout), (2, b""))
            self.assertIn(b"PT12", proc.stderr)
