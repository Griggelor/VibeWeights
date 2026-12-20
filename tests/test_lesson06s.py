"""Real German turns and the same journal across multiple Python processes."""
from pathlib import Path
import subprocess
import sys


def test_scope_lesson_processes(tmp_path):
    script = Path(__file__).resolve().parents[1] / "scripts" / "lesson06s.py"
    path = tmp_path / "Lernstand ü.sqlite"
    def run(option, lines, *, success=True):
        result = subprocess.run([sys.executable,"-X","utf8",str(script),option,str(path)],
                                input="\n".join([*lines,"Ende",""]), capture_output=True,
                                encoding="utf-8", timeout=120)
        assert (result.returncode == 0) == success, result.stderr
        return result.stdout.splitlines()

    def question(key, world):
        return f"Welche Angabe zu Paket {key} in {world} nennt das Zeichen, wenn die Farbe bekannt ist?"

    local = question("Elina", "Edgar")
    held = question("Kira", "Konrad")
    training = [question("Greta","Gunnar"),"Richtig ist Schirm.","Ganze Frageform",
                question("Hugo","Helene"),"Richtig ist Brücke.","Ja"]
    def check(text, word):
        return ["Prüfe " + text, "Richtig ist " + word + "."]

    first = run("--neu", [*check(held,"Blitz"), local, "Richtig ist Quarz.", "Nur dieser Fall",
                          "Ja", *training, *check(held,"Flügel"), *check(local,"Quarz"),
                          "Widerrufe 2"])
    assert first.count("Prüfung bestanden.") == 3
    assert "Änderung ausgeführt. Ereignis 2." in first
    saved = path.read_bytes()
    run("--neu", [], success=False)
    assert path.read_bytes() == saved

    second = run("--weiter", ["Ja", "Stand", *check(held,"Flügel"), "Widerrufe 2", "Ja",
                               *check(held,"Blitz"), *check(local,"Quarz")])
    assert second.count("Prüfung bestanden.") == 3
    assert any("Ereignis 2" in line and "Partnerwahl" in line for line in second)
    # Neither a retraction nor reopening may free the two witnesses.
    third = run("--weiter", [*training, *check(held,"Blitz"), "Widerrufe 1", "Ja",
                              *check(local,"Sonne"), "Stand"])
    assert "Für diese Form fehlen unabhängige Gegenproben. Keine Änderung." in third
    assert third.count("Prüfung bestanden.") == 2
    assert third[-1] == "Keine aktive Korrektur."
