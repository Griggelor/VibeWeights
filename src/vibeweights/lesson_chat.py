"""Local German PT04 classroom. No network, external model or automatic adoption."""
import argparse
from contextlib import ExitStack
from pathlib import Path
import sys

from .lesson_de import parse
from .lesson_weights import Expert

UNKNOWN = "Unbekannt."
HELP = """Du kannst mir in fiktiven Welten den Weg von Paketen beibringen.
  In Nord trägt Paket Mira das Zeichen Stern.
  In Nord gehen Pakete mit Stern nach Berlin.
  Wohin geht Paket Mira in Nord?
Jede Aussage einzeln mit Ja bestätigen oder mit Nein verwerfen.
  Korrektur: In Nord gehen Pakete mit Stern nach Bonn.
  Vergiss das Ziel für Stern in Nord.
Mit Hilfe siehst du die Beispiele erneut. Ende schließt den Dialog."""


class Classroom:
    def __init__(self, model=None, *, journal=None, frozen=False):
        if journal is not None and (model is not None or frozen):
            raise ValueError("Genau eine Quelle wählen.")
        self.model = model if model is not None else Expert()
        self.journal = journal
        self.frozen = frozen
        self.pending = None
        self.sync()

    def sync(self):
        if self.journal is not None:
            self.model = self.journal.snapshot()

    def reply(self, text):
        command = text.strip().lower()
        if self.pending is not None:
            if command not in ("ja", "nein", "abbruch"):
                return "Bitte zuerst mit Ja oder Nein entscheiden."
            item, source, expected, child = self.pending
            self.pending = None
            if command != "ja":
                return "Verworfen."
            if self.journal is None:
                self.model = child
            else:
                self.journal.apply(item, source, expected)
                self.sync()
            return "Widerrufen." if item.action == "withdraw" else "Gelernt."
        if command == "hilfe":
            return HELP
        try:
            q = parse(text)
        except ValueError:
            return "Bitte formuliere einen eindeutigen Satz mit Welt und Namen. Hilfe zeigt Beispiele."
        self.sync()
        if q.action == "ask":
            return self.model.answer(q) or UNKNOWN
        if self.frozen:
            return "Dieses Modell beantwortet nur Fragen."
        old = self.model._read((q.world, q.kind, q.key))
        if q.action == "withdraw" and old is None:
            return "Diese Zuordnung ist unbekannt."
        if q.action == "teach" and old == q.value:
            return "Das habe ich bereits gelernt."
        child = self.model.revise(q)
        expected = self.journal.expected(q) if self.journal else None
        self.pending = (q, text, expected, child)
        what = "Zeichen von Paket" if q.kind == "sign" else "Ziel für"
        change = f"von {old} auf {q.value} ändern" if old else f"als {q.value} lernen"
        if q.action == "withdraw":
            change = f"({old}) widerrufen"
        return f"In {q.world} das {what} {q.key} {change}? Ja/Nein"


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    source = cli.add_mutually_exclusive_group()
    source.add_argument("--model", type=Path, help="Nur Fragen an diesen gespeicherten Stand")
    source.add_argument("--resume", type=Path, help="Mit einer Kopie weiterlernen")
    source.add_argument("--journal", type=Path, help="Lokales VibeWeights-Journal (Projektinstallation)")
    cli.add_argument("--owner", help="Besitzer des privaten Unterrichtsjournals")
    cli.add_argument("--save", type=Path, help="Bei Ende in eine neue Datei speichern")
    args = cli.parse_args(argv)
    if bool(args.owner) != (args.journal is not None):
        cli.error("--journal und --owner zusammen verwenden.")
    if args.save and (args.model or args.save.exists() or args.save == args.journal):
        cli.error("Zum Speichern einen neuen Dateinamen im Lernmodus wählen.")
    with ExitStack() as stack:
        journal = model = None
        if args.journal is not None:
            if not Path(__file__).with_name("lesson_journal.py").is_file():
                cli.error("Der Journalmodus benötigt das installierte GitHub-Projekt. Hier --save verwenden.")
            from .lesson_journal import open_journal
            journal = stack.enter_context(open_journal(args.journal, args.owner))
        path = args.model or args.resume
        if path:
            with path.open("rb") as f:
                model = Expert.loads(f.read(131073))
        chat = Classroom(model, journal=journal, frozen=bool(args.model))
        interactive = sys.stdin.isatty()
        if interactive:
            if args.model:
                print("Gespeicherter Stand. Nur Fragen, keine späteren Änderungen aus dem Journal.")
            else:
                print(HELP)
                if journal:
                    print("Bestätigte Lektionen werden im lokalen Journal gespeichert und zum Lernen verwendet.")
                elif not args.save:
                    print("Übungsmodus. Ohne --save endet diese Sitzung ohne Speicherung.")
                if args.save:
                    print("Die neue Modelldatei enthält die gelernten Namen und Zuordnungen.")
        while True:
            try:
                line = input("> " if interactive else "")
            except EOFError:
                break
            if line.strip().lower() == "ende":
                break
            try:
                print(chat.reply(line))
            except ValueError as exc:
                print(f"Vorgang angehalten. {exc}")
        if args.save:
            chat.sync()
            data = chat.model.dumps()
            Expert.loads(data)
            with args.save.open("xb") as f:
                f.write(data)
            if interactive:
                print("Gespeichert in", args.save)


if __name__ == "__main__":
    main()
