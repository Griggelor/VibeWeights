"""Kleine CLI für die synthetische PT06T-Übung."""
import argparse
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import sys
import tempfile

from trial_scope06s import LIVE, corpus, laboratory, pair, setup, start
from vibeweights.pages08 import PagedClassroom
from vibeweights.retention07 import marker, require_marker
from vibeweights.transfer06t import Classroom, Dialog, grounding


def lesson(path, resume, expected=None, *, paged=False):
    mode = PagedClassroom if paged else Classroom
    tasks = corpus()
    profiles, sensor = setup(tasks, False)
    controls = [pair(r, f["kind"] in {"sign", "toy"})
                for f in tasks for r in f["check"]]
    if resume:
        if not path.is_file():
            raise ValueError("Keine gespeicherte Übung gefunden.")
        with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
            if not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='scope_events06s'").fetchone():
                raise ValueError("Keine PT06T-Übung.")
            row = db.execute("SELECT event FROM scope_events06s WHERE session=? AND number=0",
                             (LIVE,)).fetchone()
            if not row:
                raise ValueError("Keine PT06T-Sitzung.")
            origin = json.loads(row[0])
            modes = {cls.format_tag: cls for cls in (Classroom, PagedClassroom)}
            if not isinstance(origin, dict) or not isinstance(origin.get("transfer"), str) or origin["transfer"] not in modes:
                raise ValueError("Keine bekannte Sprachübung.")
            mode = modes[origin["transfer"]]
    else:
        path.touch(exist_ok=False)
    with laboratory(path, profiles, sensor) as pop:
        if not resume:
            start(pop, sensor, tasks, 0)
        classroom = mode(pop, sensor, LIVE, grounding(tasks), controls, review="both")
        if expected is not None:
            require_marker(classroom, expected)
        dialog = Dialog(classroom)
        print(mode.format_tag, "· Bitte nur Übungsdaten eingeben. Das Journal ist unverschlüsselt.")
        print("Neue Frage mit „Beobachtung mit Antwort Stern: …?“ zeigen. Belege einzeln eingeben. ")
        print("Frage eingeben oder „Prüfe “ voranstellen. „Stand“ zeigt aktive Korrekturen. "
              "„Widerrufe 1“ beantragt den Widerruf von Ereignis 1. „Ende“ beendet die Übung.", flush=True)
        for line in sys.stdin:
            text = line.rstrip("\r\n")
            command = text.strip().lower()
            if command == "ende":
                break
            if command == "stand":
                dialog = Dialog(classroom)
                print("Standkennung", marker(classroom))
                print("Offene Eingaben verworfen. Bestätigte Korrekturen bleiben gültig.")
                print("\n".join(classroom.describe_active()) or "Keine aktive Korrektur.", flush=True)
                continue
            print(dialog.reply(text), flush=True)


def main():
    parser = argparse.ArgumentParser(description="Synthetische PT06T-Übung.")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--neu", type=Path, help="Neue Übungsdatei anlegen")
    group.add_argument("--weiter", type=Path, help="PT06T-Übung fortsetzen")
    parser.add_argument("--mindestens", help="Bei --weiter die separat verwahrte Standkennung prüfen")
    parser.add_argument("--seiten", action="store_true", help="Neue Übung mit PT08A-Speicher")
    args = parser.parse_args()
    if args.seiten and args.weiter:
        parser.error("--weiter erkennt das ursprüngliche Speicherformat selbst")
    if args.mindestens is not None and not args.weiter:
        parser.error("--mindestens erfordert --weiter")
    try:
        if args.neu or args.weiter:
            lesson(args.neu or args.weiter, args.weiter is not None, args.mindestens, paged=args.seiten)
        else:
            with tempfile.TemporaryDirectory() as tmp:
                print("Temporäre Sitzung. Der Stand wird beim Beenden gelöscht.")
                lesson(Path(tmp) / "lesson.sqlite", False, paged=args.seiten)
    except (OSError, sqlite3.Error, ValueError) as exc:
        parser.error(f"Die Übung wurde angehalten. {exc}")


if __name__ == "__main__":
    main()
