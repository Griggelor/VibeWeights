"""PT06. Explicit, ephemeral clarification before creating a PT05 proposal."""
from .link_chat import Classroom, HELP
from .phrasing06 import clean, parse, world_answer

GUIDE = """Du kannst auch nach und nach unterrichten.

  Das Paket Mira trägt das Zeichen Stern.
  In Nord.
  Ja
  Welches Zeichen trägt das Paket Mira?
  Nord

  Tier Fina spielt in Wald mit Ball.
  Ja
  Womit spielt das Tier Fina in Wald?

Ich frage nach der Welt, wenn sie fehlt. Jede Eingabe braucht einen eigenen
Namen. Nein bricht die Rückfrage oder den Entwurf ab. Eine andere Eingabe
während einer Bestätigung verwirft den Entwurf. Bitte den neuen Satz wiederholen.

""" + HELP
REPHRASE = "Bitte nenne einen eindeutigen Namen und eine Beziehung. Hilfe zeigt Beispiele."


class Tutor(Classroom):
    def __init__(self, model=None, *, frozen=False, commit=None):
        super().__init__(model, frozen=frozen, commit=commit)
        self.clarification = None

    def reply(self, text):
        try:
            command = clean(text)
        except ValueError:
            self.pending = self.clarification = None
            return REPHRASE
        if self.pending is not None:
            if command in ("ja", "nein", "abbruch"):
                return super().reply(command)
            # Never keep an old proposal armed across a new or ambiguous turn.
            self.pending = None
            return "Offener Vorschlag verworfen. Bitte den neuen Satz erneut eingeben."
        if self.clarification is not None:
            request = self.clarification
            self.clarification = None
            if command in ("nein", "abbruch"):
                return "Verworfen."
            try:
                world = world_answer(text)
            except ValueError:
                return "Rückfrage abgebrochen. Bitte den vollständigen Satz erneut eingeben."
            return self.respond(request.complete(world), why=request.why)
        if command == "hilfe":
            return GUIDE
        if command == "stand":
            return super().reply(command)
        if command in ("ja", "nein", "abbruch"):
            return "Es ist kein Vorschlag offen."
        try:
            request = parse(text)
        except ValueError:
            return REPHRASE
        if not request.item.world:
            self.clarification = request
            return "Welche Welt meinst du? Zum Beispiel Nord oder In Süd. Nein bricht ab."
        return self.respond(request.item, why=request.why)
