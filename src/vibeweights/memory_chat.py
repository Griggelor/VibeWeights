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
        "Und die Farbe? / Und der Standort? / Sprache: ... / Ende")


# Conservative host checks for this single-assertion interface. These cues
# deliberately reject some legitimate statements and cannot prove uniqueness.
QUESTION_START = frozenset("wer wen wem wessen was wie wo wohin woher wann warum welche welcher welches welchen welchem ist sind hat haben steht liegt befindet kann könnte".split())
PRONOUNS = frozenset("ich du er sie es wir ihr mich dich ihn uns euch man jemand niemand etwas dieser diese dieses der die das".split())
AMBIGUOUS = frozenset("und oder sowie aber beziehungsweise bzw weder noch nicht kein keine keinen keiner keinem keines".split())


def single_assertion(text):
    words = re.findall(r"[\w-]+", text.casefold())
    return bool(words and words[0] not in QUESTION_START
                and not set(words).intersection(AMBIGUOUS)
                and not re.search(r"[?？;!,\n\r]|\.(?!$)", text))


def plausible_fields(fact):
    subject, relation, value = (fact[k].casefold() for k in ("subject", "relation", "value"))
    return (subject not in PRONOUNS and value not in PRONOUNS
            and len({subject, relation, value}) == 3)


class MemoryChat:
    def __init__(self, app, world, session, *, semantic=False):
        self.app = app
        self.world = world
        self.session = session
        self.subject = None
        self.pending = None
        self.semantic = semantic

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

        if key.startswith("sprache:"):
            if not self.semantic:
                return "Freie Interpretation ist nicht aktiviert."
            utterance = text[len("sprache:"):].strip()
            if not utterance:
                return "Bitte eine Aussage nach Sprache: eingeben."
            if not single_assertion(utterance):
                return "Bitte eine einzelne eindeutige Aussage mit Objektname eingeben."
            proposal = self.request(utterance, "propose", interpret_text=True, chat_proposal=True)
            if proposal["status"] != "HYPOTHESIS":
                return "Keine eindeutige unterstützte Aussage erkannt."
            fact = proposal["statement"]
            if not plausible_fields(fact):
                return "Kein eindeutiger Objektname oder Wert. Bitte präzisieren."
            expected = proposal["expected"]
            self.pending = (proposal["record"], expected, fact)
            prior = proposal.get("previous_statement", {}).get("value", "unbekannt")
            owner = self.app.dialogue_mode.access.expert
            return (f"Ungeprüfter Modellvorschlag — Person: {owner}; Welt: {self.world}; "
                    f"Objekt: {fact['subject']}; Relation: {fact['relation']}; "
                    f"bisher: {prior}; Wert: {fact['value']}. Übernehmen? Ja/Nein")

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
    parser.add_argument("--modell", help="Lokales OpenAI-kompatibles Modell für Sprache:-Vorschläge")
    parser.add_argument("--port", type=int, default=1234)
    args = parser.parse_args()
    print("Fiktive Welt. Auch unbestätigte Vorschläge bleiben lokal im Journal.")
    print(HELP)
    teacher = None
    if args.modell:
        from .bootstrap import BootstrapExpert, BootstrapSpec
        teacher = BootstrapExpert(BootstrapSpec("memory-chat", args.modell, port=args.port))
    with Application(project_root(), journal_path=args.journal, dialogue_owner=args.owner,
                     dialogue_teacher=teacher, allow_dialogue_text=teacher is not None) as app:
        chat = MemoryChat(app, args.world, args.session, semantic=teacher is not None)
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

