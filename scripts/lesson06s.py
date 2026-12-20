"""German scope experiment with explicit opt-in persistence, synthetic data only."""
import argparse
from contextlib import closing
from pathlib import Path
import sqlite3
import sys
import tempfile

from trial_scope06s import Classroom, LIVE, corpus, laboratory, pair, setup, start
from vibeweights.dialog06s import Dialog


def lesson(path, resume):
    tasks = corpus()
    profiles, sensor = setup(tasks, False)
    controls = [pair(r, f["kind"] in {"sign","toy"}) for f in tasks for r in f["check"]]
    if resume:
        # Refuse unknown files before opening any schema-writing connection.
        if not path.is_file():
            raise ValueError("Keine gespeicherte Übung gefunden.")
        with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
            if not db.execute("SELECT 1 FROM scope_tip06s WHERE session=?", (LIVE,)).fetchone():
                raise ValueError("Keine PT06S-Sitzung.")
    else:
        path.touch(exist_ok=False)
    with laboratory(path, profiles, sensor) as pop:
        if not resume:
            start(pop, sensor, tasks, 0)
        classroom = Classroom(pop, sensor, LIVE, controls, review="both")
        dialog = Dialog(classroom)
        print("PT06S · Bitte nur Übungsdaten eingeben. Das Journal ist unverschlüsselt.")
        print("Frage zum Unterrichten eingeben oder „Prüfe “ voranstellen. "
              "„Stand“ zeigt aktive Korrekturen. „Widerrufe 1“ beantragt den Widerruf von Ereignis 1. "
              "„Ende“ beendet die Übung.", flush=True)
        for line in sys.stdin:
            text = line.rstrip("\r\n")
            command = text.strip().lower()
            if command == "ende":
                break
            if command == "stand":
                dialog = Dialog(classroom)
                print("Offene Eingaben verworfen. Bestätigte Korrekturen bleiben gültig.")
                print("\n".join(classroom.describe_active()) or "Keine aktive Korrektur.", flush=True)
                continue
            print(dialog.reply(text), flush=True)


def main():
    parser = argparse.ArgumentParser(description="Unterricht in der synthetischen PT06S-Übung.")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--neu", type=Path, help="Neue unverschlüsselte SQLite-Datei anlegen")
    group.add_argument("--weiter", type=Path, help="Gespeicherte PT06S-Übung fortsetzen")
    args = parser.parse_args()
    try:
        if args.neu or args.weiter:
            lesson(args.neu or args.weiter, args.weiter is not None)
        else:
            with tempfile.TemporaryDirectory() as tmp:
                print("Temporäre Sitzung. Der Stand wird beim Beenden gelöscht.")
                lesson(Path(tmp) / "lesson.sqlite", False)
    except (OSError, sqlite3.Error, ValueError) as exc:
        parser.error(f"Die Übung wurde angehalten. {exc}")


if __name__ == "__main__":
    main()
