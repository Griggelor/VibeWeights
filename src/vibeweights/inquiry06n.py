"""PT06N: Nachfrage für zwei unabhängig belegte Formulierungen."""
from .apprentice06l import describe, main, render, understand
from .context06l import Observation
from .phrasing06 import clean
from .variants06v import VariantApprentice, _ground


def _unique(model, observation):
    found = set(_ground(model, observation))
    return next(iter(found)) if len(found) == 1 else None


def _anchors(model, first, second):
    """Narrow one relation ambiguity only to *request* independent evidence.

    All initial role bindings must already agree within each observation.
    An anchor never substitutes for the unique A2 and B2 checks in reply().
    """
    left, right = (set(_ground(model, obs)) for obs in (first, second))
    if min(len(left), len(right)) != 1:
        return None
    for candidates in (left, right):
        if len({form.pattern for _, form in candidates}) != 1:
            return None
    common = [(a, b) for a in left for b in right
              if (a[0].action, a[0].kind) == (b[0].action, b[0].kind)]
    return common[0] if len(common) == 1 else None


def _different(a, b):
    return (a.world != b.world and a.key != b.key and
            (a.value is None or a.value != b.value))


class Inquiry(VariantApprentice):
    session_id = "PT06N-session-1"
    title = "PT06N"
    help_text = ("Wenn zwei unterschiedliche Formen nicht gemeinsam übernehmbar sind, "
                 "bitte jede Form mit anderen Namen und bestätigten Fakten erneut zeigen.\n\n"
                 + VariantApprentice.help_text)

    def __init__(self, model=None, grammar=None, *, frozen=False):
        super().__init__(model, grammar, frozen=frozen)
        self._inquiry = None
        self._inquiry_snapshot = None

    def _no_pair(self, first, second):
        result = super()._no_pair(first, second)
        anchors = _anchors(self.model, first, second)
        if anchors is None:
            return result
        (qa, fa), (qb, fb) = anchors
        if not _different(qa, qb) or fa.shape == fb.shape:
            return result
        for obs, item in ((first, qa), (second, qb)):
            known = understand(self.grammar, obs.text)
            if known.source == "ambiguous" or known.result not in (None, item):
                return "Widerspruch zu einer bekannten Form. Keine Übernahme."
        self._inquiry = (self.dumps(), ((first, qa, fa), (second, qb, fb)), 0, ())
        return (f"Bitte die erste Form „{render(fa)}“ mit anderen Namen und einer "
                "anderen Welt als weitere Beobachtung zeigen. Nein bricht ab.")

    def reply(self, text):
        state = self._inquiry
        if state is None:
            snapshot, self._inquiry_snapshot = self._inquiry_snapshot, None
            if snapshot is not None and (self.frozen or self.dumps() != snapshot):
                self._proposal = None
                return "Sprachvorschlag wegen geändertem Lernstand verworfen."
            return super().reply(text)
        self._inquiry = None
        snapshot, forms, index, evidence = state
        if self.frozen or self.dumps() != snapshot:
            return "Rückfrage wegen geändertem Lernstand verworfen."
        try:
            cmd = clean(text)
            if not cmd.startswith(("beobachtung: ", "beobachtung mit antwort ")):
                return "Rückfrage verworfen."
            obs = Observation.from_turn(cmd)
            grounded = _unique(self.model, obs)
            _, _, form = forms[index]
            previous = [lesson for _, lesson, _ in forms] + [q for _, q in evidence]
            if (not grounded or grounded[1] != form
                    or any(not _different(q, grounded[0]) for q in previous)):
                return "Die weitere Beobachtung belegt die gefragte Form nicht eindeutig. Keine Übernahme."
            known = understand(self.grammar, obs.text)
            if known.source == "ambiguous" or known.result not in (None, grounded[0]):
                return "Widerspruch zu einer bekannten Form. Keine Übernahme."
            if index == 0:
                self._inquiry = (snapshot, forms, 1, ((obs, grounded[0]),))
                return (f"Bitte nun die zweite Form „{render(forms[1][2])}“ mit anderen "
                        "Namen und einer anderen Welt als weitere Beobachtung zeigen. Nein bricht ab.")
            child = self.grammar
            for observation, lesson, _ in forms:
                child = child.teach(observation.text, lesson)
            examples = tuple((observation, lesson) for observation, lesson, _ in forms)
            examples += evidence + ((obs, grounded[0]),)
            for observation, lesson in examples:
                if child.predict(observation.text) != lesson:
                    return "Die Formen wären nicht eindeutig. Keine Übernahme."
            if child.forms == self.grammar.forms:
                return "Beide Formen sind bereits bekannt."
            self._proposal = child, "Gelernt."
            self._inquiry_snapshot = snapshot
            preview = " ".join(f"„{render(form)}“ ergibt {describe(lesson)}."
                               for _, lesson, form in forms)
            return (preview + " Beide Formen für alle Welten im Profil bestätigen? "
                    "Die Fakten bleiben gleich. Ja/Nein")
        except ValueError:
            return "Ungültige Beobachtung. Rückfrage verworfen."


if __name__ == "__main__":
    main(Inquiry)
