"""Exercise three cold processes, including retraction after restart."""
from pathlib import Path
import os
import sqlite3
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "lesson06t.py"


def run(path, option, *lines, ok=True):
    result = subprocess.run([sys.executable, str(SCRIPT), option, str(path)],
                            input="\n".join((*lines, "Ende", "")), text=True,
                            capture_output=True, encoding="utf-8", timeout=120,
                            env=dict(os.environ, PYTHONUTF8="1", OMP_NUM_THREADS="1"))
    assert (result.returncode == 0) == ok, (result.stdout, result.stderr)
    return result.stdout


def test_new_expression_across_three_processes(tmp_path):
    path = tmp_path / "Übung.sqlite"
    alias = "Wie lautet die Kennung von Elina im Gebiet Edgar?"
    base = "Welche Angabe zu Paket Elina in Edgar nennt das Zeichen, wenn die Farbe bekannt ist?"
    out = run(path, "--neu",
              "Beobachtung mit Antwort Stern: Wie lautet die Kennung von Ada im Gebiet Albrecht?",
              "Beobachtung mit Antwort Welle: Wie lautet die Kennung von Benno im Gebiet Britta?",
              "Ja", alias, "Richtig ist Baum.", "Nur dieser Fall", "Ja")
    assert "Sprachform bestätigt. Ereignis 1." in out and "Änderung ausgeführt. Ereignis 2." in out
    out = run(path, "--weiter", "Stand", "Prüfe " + base, "Richtig ist Baum.",
              "Prüfe " + alias, "Richtig ist Baum.", "Widerrufe 1", "Ja")
    assert out.count("Prüfung bestanden.") == 2 and "Änderung ausgeführt. Ereignis 3." in out
    out = run(path, "--weiter", alias, "Prüfe " + base, "Richtig ist Baum.",
              "Widerrufe 2", "Ja", "Prüfe " + base, "Richtig ist Sonne.")
    assert "Welche Bedeutung" in out and out.count("Prüfung bestanden.") == 2


@pytest.mark.parametrize("foreign", [True, False])
def test_preserve_other_files(tmp_path, foreign):
    path = tmp_path / "unbekannt.db"
    if foreign:
        with sqlite3.connect(path) as db:
            db.execute("CREATE TABLE scope_events06s(session,number,event)")
            db.execute("INSERT INTO scope_events06s VALUES('live',0,'{}')")
        db.close()
    else:
        path.touch()
    before = path.read_bytes()
    run(path, "--weiter", ok=False)
    run(path, "--neu", ok=False)
    assert path.read_bytes() == before


def test_reopen_requires_known_retraction(tmp_path):
    import re
    import shutil

    path, stale = tmp_path / "live.db", tmp_path / "old.db"
    question = "Welche Angabe zu Paket Elina in Edgar nennt das Zeichen, wenn die Farbe bekannt ist?"
    out = run(path, "--neu", question, "Richtig ist Baum.", "Nur dieser Fall", "Ja", "Stand")
    earlier, = re.findall(r"Standkennung (\S+)", out)
    shutil.copyfile(path, stale)
    out = run(path, "--weiter", "Widerrufe 1", "Ja", "Stand")
    latest, = re.findall(r"Standkennung (\S+)", out)
    assert latest != earlier

    def restart(db, expected):
        return subprocess.run([sys.executable, str(SCRIPT), "--weiter", str(db),
                               "--mindestens", expected], input="Stand\nEnde\n", text=True,
                              capture_output=True, encoding="utf-8", timeout=120,
                              env=dict(os.environ, PYTHONUTF8="1", OMP_NUM_THREADS="1"))

    result = restart(path, earlier)
    assert result.returncode == 0 and latest in result.stdout
    result = restart(stale, latest)
    assert result.returncode != 0 and "geforderte Stand fehlt" in result.stderr
    assert "Standkennung" not in result.stdout
