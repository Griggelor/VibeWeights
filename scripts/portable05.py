"""Local Windows entry point for the PT05 engine and optional PT06 dialogue. No installer, external service or pip."""
import argparse
from contextlib import contextmanager
import os
from pathlib import Path
import sys
import tempfile

from vibeweights.link_chat import Classroom, UNKNOWN, dialog, load_model
from vibeweights.link_weights import Links

HOME = Path(__file__).resolve().parent
FACTS = (
    "In Nord trägt Paket Mira das Zeichen Stern.",
    "In Nord hat Paket Mira die Farbe Rot.",
    "In Nord führt Stern im Standardversand nach Berlin.",
    "In Nord führt Stern im Expressversand nach Köln.",
    "In Nord führt Rot im Standardversand nach Bonn.",
    "In Nord führt Rot im Expressversand nach Mainz.",
    "In Nord trägt Paket Luna das Zeichen Mond.",
    "In Nord hat Paket Luna die Farbe Blau.",
    "In Nord führt Mond im Standardversand nach Hamburg.",
    "In Nord führt Mond im Expressversand nach Dresden.",
    "In Nord führt Blau im Standardversand nach Bremen.",
    "In Nord führt Blau im Expressversand nach Kiel.",
)
QUESTION = "Wohin geht Paket Luna in Nord?"
EXAMPLE = "Beispiel: In Nord geht Paket Mira nach Mainz."
CORRECT = "Korrektur: Beispiel: In Nord geht Paket Mira nach Berlin."
REVOKE = "Vergiss das Beispiel für Paket Mira in Nord."


@contextmanager
def locked(directory):
    directory.mkdir(exist_ok=True)
    with (directory / "sitzung.lock").open("a+b") as lock:
        lock.seek(0)
        try:
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            raise OSError("Der Lernstand ist belegt. Bitte das andere Fenster schließen.") from exc
        yield directory / "lernstand.json"
        # Closing the descriptor releases the OS lock, also after process exit.


def store(path, model):
    data = model.dumps()
    Links.loads(data)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False, prefix=".pt05-") as f:
        temp = Path(f.name)
        try:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        except BaseException:
            f.close()
            temp.unlink(missing_ok=True)
            raise
    try:
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)


def session(path, classroom=Classroom):
    try:
        model = load_model(path)
    except FileNotFoundError:
        model = Links()
    return classroom(model, commit=lambda child: store(path, child))


def expect(actual, expected):
    if actual != expected:
        raise ValueError(f"Selbstprüfung fehlgeschlagen. Erwartet {expected!r}, erhalten {actual!r}.")


def teach(chat, sentence, *, show=False):
    preview = chat.reply(sentence)
    if not preview.endswith("Ja/Nein"):
        raise ValueError(f"Bestätigung fehlt bei {sentence} ({preview})")
    result = chat.reply("Ja")
    expect(result, "Widerrufen." if sentence.startswith("Vergiss") else "Gelernt.")
    if show:
        print("  Du    ", sentence)
        print("  Modell", preview)
        print("  Du     Ja")
        print("  Modell", result)


def demo(classroom=Classroom, version="PT05"):
    chat = classroom()
    print(f"VibeWeights  |  {version}  |  Übung ohne Speicherung")
    print("Wir bestätigen zwölf Fakten automatisch. Mira ist das Lehrbeispiel.")
    print("Für Luna soll das Modell den richtigen Weg selbst auswählen.\n")
    for fact in FACTS:
        teach(chat, fact)
        print("  +", fact)

    def check(answer):
        expect(chat.reply(QUESTION), answer)
        print("\n  Du    ", QUESTION)
        print("  Modell", chat.reply("Erkläre: " + QUESTION), "\n")

    check(UNKNOWN)
    teach(chat, EXAMPLE, show=True)
    check("Kiel")
    teach(chat, CORRECT, show=True)
    check("Hamburg")
    teach(chat, REVOKE, show=True)
    check(UNKNOWN)
    print("DEMO OK  |  Dein persönlicher Lernstand bleibt unverändert.")
    if sys.stdin.isatty():
        print("\nJetzt bist du dran. Probiere einen anderen Weg aus.")
        print("  Beispiel: In Nord geht Paket Mira nach Köln.")
        print("  Ja")
        print(" ", QUESTION)
        print("  Erkläre: " + QUESTION)
        if version == "PT06":
            print("Auch möglich  Wohin geht das Paket Luna?")
            print("Antworte auf die Rückfrage mit Nord.")
        print("Mit Ende verlässt du die Übung. Für dauerhaften Unterricht öffne START.cmd.")
        dialog(chat)


def self_test(classroom=Classroom):
    with tempfile.TemporaryDirectory(dir=HOME, prefix="PT05-Prüfung ") as tmp:
        directory = Path(tmp)
        with locked(directory) as path:
            chat = session(path, classroom)
            for fact in FACTS:
                teach(chat, fact)
            expect(chat.reply(QUESTION), UNKNOWN)
            teach(chat, EXAMPLE)
            expect(chat.reply(QUESTION), "Kiel")
        with locked(directory) as path:
            chat = session(path, classroom)
            expect(chat.reply(QUESTION), "Kiel")
            teach(chat, CORRECT)
            expect(chat.reply(QUESTION), "Hamburg")
            teach(chat, REVOKE)
            expect(session(path, classroom).reply(QUESTION), UNKNOWN)
            if classroom is not Classroom:
                ask = "Das Paket Iris trägt das Zeichen Krone."
                expect("Welt" in chat.reply(ask), True)
                expect("Ja/Nein" in chat.reply("In Süd."), True)
                expect(chat.reply("Ja"), "Gelernt.")
                fresh = session(path, classroom)
                expect(fresh.reply("Welches Zeichen hat das Paket Iris in Süd?"), "Krone")
                expect(fresh.reply("Welches Zeichen hat das Paket Iris in Nord?"), UNKNOWN)
                before = path.read_bytes()
                fresh.reply("In Süd trägt es das Zeichen Mond.")
                fresh.reply("Ja")
                expect(before == path.read_bytes(), True)
    print("SELFTEST OK  |  Lernen, Neustart, Korrektur und Widerruf geprüft.")
    print("Python", sys.version.split()[0], "aus", sys.executable)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--demo", action="store_true")
    mode.add_argument("--self-test", action="store_true")
    parser.add_argument("--dialogue", action="store_true", help="PT06 mit Rückfragen")
    args = parser.parse_args()
    version = "PT06" if args.dialogue else "PT05"
    classroom = Classroom
    if args.dialogue:
        from vibeweights.dialogue06 import Tutor
        classroom = Tutor
    try:
        if args.demo:
            demo(classroom, version)
        elif args.self_test:
            self_test(classroom)
        else:
            with locked(HOME / "Daten") as path:
                chat = session(path, classroom)
                if sys.stdin.isatty():
                    print(f"VibeWeights  |  {version}  |  Privater Unterricht")
                    print("Alle mit Ja bestätigten Änderungen werden sofort lokal gespeichert.")
                    print("Lernstand", path)
                    print(chat.reply("Stand"))
                    if args.dialogue:
                        print("Probiere   Das Paket Mira trägt das Zeichen Stern.")
                        print("Antworte mit Nord auf die Rückfrage und bestätige mit Ja.")
                        print("Frage      Welches Zeichen trägt das Paket Mira in Nord?")
                    else:
                        print("Starte mit   In Nord trägt Paket Mira das Zeichen Stern.")
                    print("Hilfe zeigt die vollständige Lektion. Ende schließt das Fenster.")
                dialog(chat)
    except KeyboardInterrupt:
        print("\nUnterricht beendet.")
    except (OSError, ValueError) as exc:
        print("Unterricht angehalten.", exc, file=sys.stderr)
        print("Bitte Paket vollständig in einen beschreibbaren Ordner entpacken.", file=sys.stderr)
        print("Bei beschädigten Daten zuerst den Ordner Daten sichern.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
