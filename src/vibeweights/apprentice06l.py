"""Development dialogue for learning German phrases and scoped PT05 facts."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

from .dialogue06 import Tutor, GUIDE
from .context06l import Observation, candidates
from .induction06l import Grammar, Reading, align, tokens, MAX_BYTES
from .lesson_weights import canonical
from .link_chat import NAMES, dialog, load_model
from .link_weights import Links, LIMIT
from .phrasing06 import Request, clean, parse

HELP = """Du kannst mir eine eigene Formulierung erklären.
  Formulierung: Im Gebiet Nord kennzeichnet Stern die Sendung Mira.
  Bedeutung: In Nord trägt Paket Mira das Zeichen Stern.
  Ja
Damit lerne ich die Satzform für alle Welten deines Profils. Die Aussage
über Mira wird erst gespeichert, wenn du sie getrennt eingibst und bestätigst.
  Im Gebiet Süd kennzeichnet Mond die Sendung Jona.
  Ja
  Welches Zeichen trägt Paket Jona in Süd?
Unmittelbar nach einem bestätigten Fakt kannst du mir mit „Anders gesagt: “
eine alternative Form zeigen. Auch diese Spracheingabe erfordert ein Ja.
Du kannst mir auch zwei Situationen zeigen, deren Fakten ich schon kenne.
  Beobachtung: Im Gebiet Nord kennzeichnet Stern die Sendung Mira.
  Beobachtung: Im Gebiet Süd kennzeichnet Mond die Sendung Jona.
Bei einer Frage sage mir die bekannte Antwort zu jeder Beobachtung.
  Beobachtung mit Antwort Stern: Welche Marke hat die Sendung Mira im Gebiet Nord?
  Beobachtung mit Antwort Mond: Welche Marke hat die Sendung Jona im Gebiet Süd?
Auch möglich sind Ändere Formulierung, Vergiss Formulierung und Prüfmodus
mit „Prüfe Formulierung: “ vor dem Satz. Sprache und Fakten bleiben getrennt.

""" + GUIDE
LANGUAGE_LIMIT = MAX_BYTES
ACTIONS = {"teach": "Aussage", "ask": "Frage", "example": "Beispiel"}
SOURCE = {"direct": "Gelernte Form", "composed": "Neue Kombination", "fixed": "Grundform"}


def understand(grammar, text):
    """Fixed forms, including incomplete requests, keep their original meaning."""
    try:
        return Reading(parse(text).item, "fixed")
    except ValueError:
        return grammar.read(text)


def describe(q):
    parts = [ACTIONS.get(q.action, "Widerruf"), NAMES[q.kind], q.key, "in", q.world or "(offen)"]
    if q.value:
        parts.append("mit Wert " + q.value)
    return " ".join(parts)


def render(form):
    return " ".join({"@world": "[Welt]", "@key": "[Name]", "@value": "[Wert]"}.get(t, t)
                    for t in form.pattern)


class Apprentice(Tutor):
    grammar_type = Grammar
    session_id = "PT06L-session-1"
    title = "PT06L"
    help_text = HELP

    def __init__(self, model=None, grammar=None, *, frozen=False):
        super().__init__(model, frozen=frozen)
        self.grammar = grammar if grammar is not None else self.grammar_type()
        self._teaching = None
        self._proposal = None
        self._unparsed = None
        self._last_fact = None
        self._observation = None

    def _explain(self, phrase, q, replace):
        if q.why or q.item.action not in ACTIONS or not q.item.world:
            raise ValueError("Bitte eine vollständige Grundform mit Welt verwenden.")
        base = understand(Grammar(), phrase)
        if base.result and base.result != q.item:
            raise ValueError("Eine bekannte Grundform kann nicht umgedeutet werden.")
        form = align(phrase, q.item)
        child = self.grammar.teach(phrase, q.item, replace=replace)
        if child.predict(phrase) != q.item:
            raise ValueError("Diese Formulierung lässt mehrere Lesarten zu.")
        if child.forms == self.grammar.forms:
            return "Diese Formulierung kenne ich bereits."
        self._proposal = child, "Gelernt."
        mode = "ersetzen" if replace else "lernen"
        return (f"Für alle Welten die Form „{render(form)}“ als {describe(q.item)} "
                f"{mode}? Die Beispieldaten werden nicht übernommen. Ja/Nein")

    def _observe(self, first, cmd):
        if self.frozen:
            return "Dieses Modell beantwortet nur Fragen."
        second = Observation.from_turn(cmd)
        if first is None:
            self._observation = second
            return ("Bitte eine zweite Beobachtung in derselben Form mit anderen Namen "
                    "und anderer Welt eingeben. Nein bricht ab.")
        interpretations = candidates(self.model, first, second)
        if not interpretations:
            return "Keine gemeinsame Bedeutung im bestätigten Wissen. Keine Übernahme."
        if len(interpretations) > 1:
            return "Mehrere passende Bedeutungen. Keine Übernahme."
        a, b = interpretations[0]
        known = understand(Grammar(), second.text).result
        if known is not None and known != b:
            return "Die zweite Beobachtung widerspricht einer Grundform."
        result = self._explain(first.text, Request(a), False)
        if self._proposal is not None:
            child, _ = self._proposal
            if child.predict(second.text) != b:
                self._proposal = None
                return "Die zweite Beobachtung wäre nicht eindeutig."
            return f"Zweite Situation ergibt {describe(b)}. " + result
        return result

    def reply(self, text):
        observation, self._observation = self._observation, None
        last, confirmed = self._unparsed, self._last_fact
        self._unparsed = self._last_fact = None
        try:
            cmd = clean(text)
        except ValueError:
            self._teaching = self._proposal = self.pending = self.clarification = None
            return "Ungültige Eingabe. Offene Schritte verworfen."
        if self.pending is not None or self.clarification is not None:
            previous = self.pending
            answer = super().reply(text)
            if previous and cmd == "ja" and previous[0].action in ("teach", "example"):
                self._last_fact = previous[0]
            return answer
        if self._proposal:
            grammar, message = self._proposal
            self._proposal = None
            if cmd != "ja":
                return "Sprachvorschlag verworfen."
            self.grammar = grammar
            return message
        teaching = self._teaching
        self._teaching = None
        try:
            if teaching and not cmd.startswith("bedeutung: "):
                return "Beispiel verworfen. Bitte bei Bedarf neu beginnen."
            observing = cmd.startswith(("beobachtung: ", "beobachtung mit antwort "))
            if observation is not None and not observing:
                return "Beobachtungen verworfen."
            if observing:
                return self._observe(observation, cmd)
            if cmd == "hilfe":
                return self.help_text
            if cmd == "stand":
                return f"Sprachformen {len(self.grammar.forms)} | " + super().reply(text)
            if cmd.startswith("anders gesagt: "):
                if confirmed is None or self.frozen:
                    return "Bitte direkt nach einem bestätigten Eintrag umformulieren."
                return self._explain(cmd.split(": ", 1)[1], Request(confirmed), False)
            if cmd.startswith("prüfe formulierung: "):
                reading = understand(self.grammar, cmd.split(": ", 1)[1])
                if reading.result is None:
                    return "Keine eindeutige Lesart."
                return SOURCE[reading.source] + " · " + describe(reading.result)
            if cmd.startswith(("formulierung: ", "ändere formulierung: ",
                               "vergiss formulierung: ", "bedeutung: ")):
                if self.frozen:
                    return "Dieses Modell beantwortet nur Fragen."
                payload = cmd.split(": ", 1)[1]
                if cmd.startswith("bedeutung: "):
                    if teaching is None and last is None:
                        return "Bitte zuerst die neue Formulierung eingeben."
                    phrase, replace = teaching or (last, False)
                    return self._explain(phrase, parse(payload), replace)
                tokens(payload)
                if cmd.startswith("vergiss formulierung: "):
                    child = self.grammar.forget(payload)
                    self._proposal = child, "Widerrufen."
                    return ("Die gesamte Satzform in diesem Profil widerrufen? "
                            "Bereits gelernte Fakten bleiben bestehen. Ja/Nein")
                self._teaching = payload, cmd.startswith("ändere ")
                return "Wie lautet die Bedeutung? Bitte mit Bedeutung: und einem bekannten Satz antworten."
            if cmd in ("ja", "nein", "abbruch", "ende"):
                return super().reply(text)
            reading = understand(self.grammar, text)
            if reading.source == "fixed":
                return super().reply(text)
            if reading.result is not None:
                return self.respond(reading.result)
            if reading.source == "ambiguous":
                return "Mehrere Lesarten. Bitte eine eindeutige Grundform verwenden."
            if reading.source == "unknown" and not self.frozen:
                self._unparsed = cmd
                return ("So kenne ich den Satz noch nicht. Du kannst direkt mit Bedeutung: "
                        "und einer bekannten Form antworten.")
            return "Keine eindeutige Lesart. Bitte den Satz neu formulieren."
        except ValueError as exc:
            self._teaching = self._proposal = None
            return f"Keine Übernahme. {exc}"

    def dumps(self):
        # Never persist raw turns, incomplete requests or pending approvals.
        body = {"format": self.session_id, "facts": json.loads(self.model.dumps()),
                "language": json.loads(self.grammar.dumps())}
        return canonical(dict(session=body, sha256=sha256(canonical(body)).hexdigest())) + b"\n"

    @classmethod
    def loads(cls, raw, *, frozen=False):
        if type(raw) is not bytes or len(raw) > LIMIT + LANGUAGE_LIMIT + 512:
            raise ValueError("Ungültige Größe der Sitzung.")
        try:
            data = json.loads(raw)["session"]
            facts = Links.loads(canonical(data["facts"]) + b"\n")
            language = cls.grammar_type.loads(canonical(data["language"]) + b"\n")
            obj = cls(facts, language, frozen=frozen)
            if obj.dumps() != raw:
                raise ValueError
            return obj
        except (ValueError, KeyError, TypeError, RecursionError, IndexError) as exc:
            raise ValueError("Ungültige oder beschädigte Sitzung.") from exc


def main(learner=Apprentice):
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--resume", type=Path, help="Mit bestehender Sitzung weiterlernen")
    source.add_argument("--model", type=Path, help="Sitzung nur abfragen")
    source.add_argument("--facts", type=Path, help="Kopie der PT05/PT06-Fakten übernehmen")
    parser.add_argument("--save", type=Path, help="Bei Ende eine neue Sitzung speichern")
    args = parser.parse_args()
    if args.save and (args.model or args.save.exists()):
        parser.error("Bitte eine neue Zieldatei im Lernmodus wählen.")
    try:
        path = args.model or args.resume
        if path:
            with path.open("rb") as f:
                chat = learner.loads(f.read(LIMIT + LANGUAGE_LIMIT + 513), frozen=bool(args.model))
        else:
            chat = learner(load_model(args.facts) if args.facts else None)
        if sys.stdin.isatty():
            print(f"{learner.title} · lokaler Forschungsdialog. Hilfe zeigt Beispiele. Ende beendet.")
            print("Nur Fragen." if args.model else (
                f"Bei Ende speichern in {args.save}" if args.save else "Übung ohne Speicherung."))
        dialog(chat)
        if args.save:
            raw = chat.dumps()
            learner.loads(raw)
            with args.save.open("xb") as f:
                f.write(raw)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
