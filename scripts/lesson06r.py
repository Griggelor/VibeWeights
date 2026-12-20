"""Temporary, supervised German classroom for the synthetic PT06R laboratory."""
from pathlib import Path
import sys
import tempfile

from trial_relearn06r import (LIVE, Sensor, corpus, episode, laboratory, observe, profiles,
                             rehearse, supervision)
from vibeweights.link_chat import UNKNOWN
from vibeweights.phrasing06 import clean, name


def assessor(value):
    """One explicit teacher value scores all completed text comparisons."""
    def judge(texts):
        answers = [s for s in texts if s != UNKNOWN and not s.endswith("?")]
        ok = answers == [value]
        return ok, float(ok)
    return judge


def classroom(lines, directory):
    tasks = corpus()
    snapshots, _ = profiles(tasks, False)
    sensor = Sensor.fit([row["text"] for f in tasks for row in f["teach"]])
    journal = directory / "classroom.sqlite"
    with laboratory(journal, snapshots, sensor) as pop:
        lessons = [supervision(r) for f in tasks for r in (f["teach"][0], *f["practice"])]
        rehearse(pop, sensor, lessons, session=LIVE, control="control")
    question = value = None
    check = False
    yield ("PT06R · Synthetischer Unterricht. Nur Übungsdaten eingeben. "
           "Das temporäre Journal wird beim Beenden gelöscht. "
           "Frage zum Lernen eingeben oder zum Testen „Prüfe “ voranstellen. Ende beendet.")
    for turn, line in enumerate(lines):
        try:
            text = line.rstrip("\r\n")
            command = clean(text)
            if command == "ende":
                break
            if command in ("nein", "abbruch"):
                question = value = None
                yield "Verworfen."
                continue
            if question is None:
                check = command.startswith("prüfe ")
                candidate = command.removeprefix("prüfe ")
                if not candidate.endswith("?") or sensor.impulse(candidate)[-1]:
                    yield "Unbekannte Frageform. Bitte eine Frage aus dem Kurs stellen."
                    continue
                question = candidate
                yield "Welche Antwort gilt? Bitte mit „Richtig ist“ und einem Wort antworten oder mit „Nein“ abbrechen."
                continue
            if value is None:
                if not command.startswith("richtig ist "):
                    raise ValueError
                value = name(command.removeprefix("richtig ist ").removesuffix("."))
                action = "nur prüfen" if check else "als Unterricht verwenden"
                yield f"„{value}“ für „{question}“ {action}? Ja/Nein"
                continue
            if command != "ja":
                raise ValueError
        except ValueError:
            question = value = None
            yield "Ungültige Eingabe. Vorgang verworfen."
            continue

        # No expected answer is passed to the peers. Reopen for every turn.
        with laboratory(journal, snapshots, Sensor.loads(sensor.dumps())) as pop:
            args = pop, sensor, LIVE, f"turn-{turn}", question, assessor(value)
            if check:
                r = episode(*args)
                message = ("Prüfung bestanden." if r["verified"] else "Prüfung nicht bestanden.")
            else:
                r = observe(*args)
                message = {
                    "pending": "Ein möglicher Ersatz hat geholfen. Bitte eine andere Frage derselben Form zeigen.",
                    "corrected": "Einladung nach zwei passenden Beispielen geändert.",
                    "verified": "Die bisherige Zusammenarbeit passt. Keine Änderung.",
                    "no-unique-replacement": "Kein eindeutiger Ersatz. Keine Änderung.",
                    "no-invited-pair": "Kein einzelner eingeladener Partner. Keine Änderung.",
                }[r["decision"]]
        question = value = None
        yield message


def main():
    with tempfile.TemporaryDirectory() as tmp:
        for message in classroom(sys.stdin, Path(tmp)):
            print(message, flush=True)


if __name__ == "__main__":
    main()
