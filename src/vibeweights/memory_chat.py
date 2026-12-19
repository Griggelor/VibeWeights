"""Local, controlled German dialogue over the existing fictional-world ledger."""
import argparse
from pathlib import Path
import re
import unicodedata

from .abi import ContractError
from .application import Application
from .paths import project_root


NAME = r"[A-Za-zÄÖÜäöüß][\w-]{0,39}"
ASSERT = re.compile(fr"(Die Farbe von|Der Standort von) ({NAME}) ist ({NAME})\.?", re.I)
ASK = re.compile(fr"(Welche Farbe hat|Wo ist) ({NAME})\?", re.I)
FOLLOW = re.compile(fr"Jetzt (Farbe|Standort)\s*:\s*({NAME})\.?", re.I)
HELP = ("Beispiele: Die Farbe von Luma ist rot. / Ja / Welche Farbe hat Luma? / "
        "Der Standort von Luma ist Berlin. / Wo ist Luma? / Jetzt Farbe: blau / "
        "Und die Farbe? / Und der Standort? / Ende")


class MemoryChat:
    def __init__(self, app, world, session):
        self.app = app
        self.world = world
        self.session = session
        self.subject = None
        self.pending = None

    def request(self, text, action, **kwargs):
        return self.app.semantic_fact(text, action=action, session=self.session,
                                      world=self.world, **kwargs)

    def reply(self, text):
        text = unicodedata.normalize("NFC", text.strip())
        key = text.casefold()
        if self.pending is not None:
            if key not in ("ja", "nein"):
                return "Bitte zuerst mit Ja oder Nein entscheiden."
            proposal, expected, fact = self.pending
            self.pending = None
            if key == "nein":
                return "Nicht übernommen."
            self.request(text, "adopt", proposal_id=proposal, expected=expected)
            self.subject = fact["subject"]
            return f"Für {self.world} übernommen."

        value = None
        if match := ASSERT.fullmatch(text):
            phrase, subject, value = match.groups()
        elif match := ASK.fullmatch(text):
            phrase, subject = match.groups()
        elif key in ("und die farbe?", "und der standort?") or FOLLOW.fullmatch(text):
            if self.subject is None:
                return "Welches Objekt meinst du? Bitte nenne den Namen."
            subject = self.subject
            phrase = key
            if match := FOLLOW.fullmatch(text):
                phrase, value = match.groups()
        else:
            return HELP

        relation = "Farbe" if "farbe" in phrase.casefold() else "Standort"
        query = dict(subject=subject, relation=relation)
        current = self.request(f"{relation} von {subject}?", "recall", query=query)
        if current["status"] not in ("UNKNOWN", "SCOPED_ASSUMPTION"):
            raise ContractError("unexpected recall status")
        known = current["status"] == "SCOPED_ASSUMPTION"
        if value is None:
            self.subject = subject
            return current["statement"]["value"] if known else "Unbekannt."
        expected = current["record"] if known else None
        fact = dict(query, value=value)
        proposal = self.request(text, "propose", fact=fact, expected=expected)
        self.pending = (proposal["record"], expected, fact)
        prior = current["statement"]["value"] if known else "unbekannt"
        return f"{self.world}: {relation} von {subject} von {prior} auf {value} ändern? Ja/Nein"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--journal", type=Path, required=True)
    parser.add_argument("--owner", required=True)
    parser.add_argument("--world", required=True)
    parser.add_argument("--session", required=True)
    args = parser.parse_args()
    print("Fiktive Welt. Auch unbestätigte Vorschläge bleiben lokal im Journal.")
    print(HELP)
    with Application(project_root(), journal_path=args.journal, dialogue_owner=args.owner) as app:
        chat = MemoryChat(app, args.world, args.session)
        while True:
            try:
                line = input("> ")
            except EOFError:
                break
            if line.strip().casefold() == "ende":
                break
            try:
                print(chat.reply(line))
            except ContractError as error:
                print("Vorgang abgelehnt.", error)


if __name__ == "__main__":
    main()
