"""A teacher supplies words for two lessons and a frozen third question."""
from pathlib import Path
import subprocess
import sys


def test_supervised_process_corrects_partner_after_two_confirmations():
    q = "Welche Angabe zu Paket {} in {} ist das Zeichen, wenn die Farbe feststeht?"
    a, b, held = q.format("Isidor", "Ines"), q.format("Jasper", "Johanna"), q.format("Kaspar", "Klara")
    frozen = ["Prüfe " + held, "Richtig ist Wolke.", "Ja"]
    lines = [*frozen, a, "Richtig ist Schiff.", "Nein", b, "Richtig ist Uhr.", "Ja",
             *frozen, a, "Richtig ist Schiff.", "Ja", *frozen, "Ende"]
    script = Path(__file__).resolve().parents[1] / "scripts" / "lesson06r.py"
    result = subprocess.run([sys.executable, "-X", "utf8", str(script)], input="\n".join(lines)+"\n",
                            encoding="utf-8", capture_output=True, timeout=120, check=True)
    out = result.stdout.splitlines()
    assert [s for s in out if s.startswith("Prüfung ")] == [
        "Prüfung nicht bestanden.", "Prüfung nicht bestanden.", "Prüfung bestanden."]
    assert out.count("Verworfen.") == 1
    assert sum("Ein möglicher Ersatz" in s for s in out) == 1
    assert out.count("Einladung nach zwei passenden Beispielen geändert.") == 1
    assert all(value not in result.stdout for value in ("Turm", "Vogel", "Zacken"))
