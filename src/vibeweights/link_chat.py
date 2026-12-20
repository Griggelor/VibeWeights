"""German PT05 classroom. Only a confirmed proposal can update a model."""
import argparse
from pathlib import Path
import sys

from .link_de import parse
from .link_weights import DOMAIN, LIMIT, PATHS, Links

UNKNOWN = "Unbekannt."
NAMES = dict(sign="Zeichen", color="Farbe", standard="Standardversand",
             express="Expressversand", food="Futter", toy="Spielzeug",
             morning="Morgen", evening="Abend", journey="Paketbeispiel", care="Tierbeispiel")
HELP = """So lerne ich in einer Welt, welche zwei Schritte zusammengehören.
Jede Aussage einzeln eingeben. Erst mit Ja übernehmen oder mit Nein verwerfen.

  In Nord trägt Paket Mira das Zeichen Stern.
  In Nord hat Paket Mira die Farbe Rot.
  In Nord führt Stern im Standardversand nach Berlin.
  In Nord führt Stern im Expressversand nach Köln.
  In Nord führt Rot im Standardversand nach Bonn.
  In Nord führt Rot im Expressversand nach Mainz.
  Beispiel: In Nord geht Paket Mira nach Mainz.

Jetzt ein neues Paket mit eigener Farbe und eigenem Ziel ausprobieren.
  In Nord hat Paket Luna die Farbe Blau.
  In Nord führt Blau im Expressversand nach Kiel.
  Wohin geht Paket Luna in Nord?
  Erkläre: Wohin geht Paket Luna in Nord?

Auch möglich sind Tier, Futter, Spielzeug, Morgen und Abend.
  In Nord hat Tier Fina das Futter Heu.
  In Nord hat Tier Fina das Spielzeug Ball.
  In Nord führt Heu am Morgen zu Anna.
  In Nord führt Heu am Abend zu Erik.
  In Nord führt Ball am Morgen zu Ida.
  In Nord führt Ball am Abend zu Finn.
  Beispiel: In Nord betreut Anna das Tier Fina.
  Wer betreut Tier Fina in Nord?

  Korrektur: Beispiel: In Nord geht Paket Mira nach Berlin.
  Vergiss das Beispiel für Paket Mira in Nord.
  Vergiss die Farbe von Paket Luna in Nord.
Stand zeigt die Belegung. Hilfe zeigt diese Anleitung. Ende schließt den Dialog."""


def _selection(model, world, domain):
    selector = model.selector(domain)
    n, missing, *_ = selector.scores(world)
    if not n:
        return "Es fehlt ein Beispiel."
    if missing:
        return "Bei einem Lehrbeispiel fehlen Angaben für die vier möglichen Wege."
    candidates = selector.options(world, domain)
    if not candidates:
        return "Kein Weg passt zu allen Beispielen."
    if len(candidates) > 1:
        return f"{len(candidates)} Wege passen. Ich brauche ein weiteres Beispiel."
    a, b = candidates[0]
    return f"Ich verwende {NAMES[a]} und {NAMES[b]}."


def explain(model, q):
    path, mid, answer = model.trace(q)
    if q.kind not in PATHS:
        return f"{NAMES[q.kind]} für {q.key} in {q.world} ergibt {answer or UNKNOWN}"
    if path is None:
        return UNKNOWN + " " + _selection(model, q.world, q.kind)
    first, second = map(NAMES.get, path)
    if mid is None:
        return f"{UNKNOWN} Mir fehlt {first} für {q.key} in {q.world}."
    if answer is None:
        return f"{UNKNOWN} {first} ergibt {mid}. Mir fehlt {second} für {mid} in {q.world}."
    return f"{answer}. In {q.world} ergibt {first} für {q.key} den Wert {mid}, dann ergibt {second} für {mid} das Ziel {answer}."


class Classroom:
    def __init__(self, model=None, *, frozen=False, commit=None):
        self.model = model if model is not None else Links()
        self.pending = None
        self.frozen = frozen
        self.commit = commit

    def reply(self, text):
        command = text.strip().lower()
        if self.pending is not None:
            if command not in ("ja", "nein", "abbruch"):
                return "Bitte zuerst mit Ja oder Nein entscheiden."
            q, child = self.pending
            self.pending = None
            if command != "ja":
                return "Verworfen."
            if self.commit:
                self.commit(child)
            self.model = child
            return "Widerrufen." if q.action == "withdraw" else "Gelernt."
        if command == "hilfe":
            return HELP
        if command == "stand":
            return " | ".join(f"{NAMES[k]} {len(b.keys)}/64"
                              for k, b in zip(NAMES, self.model.banks, strict=True))
        why = command.startswith("erkläre: ")
        try:
            q = parse(text.strip()[9:] if why else text)
            if why and q.action != "ask":
                raise ValueError
        except ValueError:
            return "Das ist für mich nicht eindeutig. Bitte nutze eine Satzform aus Hilfe."
        return self.respond(q, why=why)

    def respond(self, q, *, why=False):
        if q.action == "ask":
            return explain(self.model, q) if why else self.model.answer(q) or UNKNOWN
        if self.frozen:
            return "Dieses Modell beantwortet nur Fragen."
        old = self.model.current(q)
        if q.action == "withdraw" and old is None:
            return "Dazu kenne ich keinen Eintrag."
        if old is not None and old == q.value:
            return "Das habe ich bereits gelernt."
        child = self.model.revise(q)
        domain = DOMAIN[q.kind]
        before = _selection(self.model, q.world, domain)
        after = _selection(child, q.world, domain)
        what = f"{NAMES[q.kind]} für {q.key} in {q.world}"
        if q.action == "withdraw":
            change = f"({old}) widerrufen"
        elif old is not None:
            change = f"von {old} auf {q.value} ändern"
        else:
            change = f"als {q.value} lernen"
        impact = " " + after if q.kind in PATHS or before != after else ""
        self.pending = q, child
        return f"{what} {change}?{impact} Ja/Nein"


def load_model(path):
    with path.open("rb") as source:
        return Links.loads(source.read(LIMIT + 1))


def dialog(chat):
    interactive = sys.stdin.isatty()
    while True:
        try:
            line = input("> " if interactive else "")
        except EOFError:
            return
        if line.strip().lower() == "ende":
            return
        if not line.strip():
            if not interactive:
                print("Bitte einen Satz eingeben.")
            continue
        try:
            print(chat.reply(line))
        except ValueError as exc:
            print(f"Vorgang angehalten. {exc}")


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    source = cli.add_mutually_exclusive_group()
    source.add_argument("--model", type=Path, help="Gespeicherten Stand nur abfragen")
    source.add_argument("--resume", type=Path, help="Mit einer Kopie weiterlernen")
    cli.add_argument("--save", type=Path, help="Bei Ende in eine neue Datei speichern")
    args = cli.parse_args(argv)
    if args.save and (args.model or args.save.exists()):
        cli.error("Zum Speichern einen neuen Dateinamen im Lernmodus wählen.")
    path = args.model or args.resume
    try:
        chat = Classroom(load_model(path) if path else None, frozen=bool(args.model))
        if sys.stdin.isatty():
            print(HELP)
            print("Nur Fragen." if args.model else (
                f"Bei Ende speichern in {args.save}" if args.save else "Übung ohne Speicherung."))
        dialog(chat)
        if args.save:
            data = chat.model.dumps()
            Links.loads(data)
            with args.save.open("xb") as dest:
                dest.write(data)
    except (OSError, ValueError) as exc:
        cli.error(str(exc))


if __name__ == "__main__":
    main()
