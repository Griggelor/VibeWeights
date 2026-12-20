"""Opt-in research peer for a trusted, shared, synthetic PT06V classroom.

Only the question can be relayed. No supervision, language change or direct
release. Use a separate Cooperation journal for this experiment. Session
snapshots and episode journals may contain unencrypted text.
"""
from hashlib import sha256

from .apprentice06l import understand
from .dialogue_learning import pin, require
from .induction06l import tokens
from .link_chat import UNKNOWN
from .link_de import parse
from .social_native_text import TextPeer
from .variants06v import VariantApprentice


_QUESTIONS = {
    "sign": "Welches Zeichen trägt Paket {key} in {world}?",
    "color": "Welche Farbe hat Paket {key} in {world}?",
    "standard": "Wohin führt {key} im Standardversand in {world}?",
    "express": "Wohin führt {key} im Expressversand in {world}?",
    "food": "Was frisst Tier {key} in {world}?",
    "toy": "Womit spielt Tier {key} in {world}?",
    "morning": "Wohin führt {key} am Morgen in {world}?",
    "evening": "Wohin führt {key} am Abend in {world}?",
    "journey": "Wohin geht Paket {key} in {world}?",
    "care": "Wer betreut Tier {key} in {world}?",
}


def _receipt(text, prefix, limit):
    # This deterministic peer counts UTF-8 bytes, not language-model tokens.
    encoded = text.encode("utf-8")
    require(0 < len(encoded) <= limit, "PT06M whole response exceeds budget")
    return dict(text=text, tokens=list(encoded), terminated=True,
                prefix_sha256=pin(prefix), prefix_tokens=len(prefix.encode("utf-8")))


class ClassroomPeer(TextPeer):
    """Two-way query relay. Identical algorithm for all local profiles."""

    def __init__(self, owner, snapshot):
        self.id = owner
        self._profile = VariantApprentice.loads(snapshot, frozen=True)
        self.artifact_sha256 = self._identity()

    def _identity(self):
        return pin(["PT06M-utf8-1", self.id, sha256(self._profile.dumps()).hexdigest()])

    def assert_live(self):
        require(self._profile.frozen and self._identity() == self.artifact_sha256,
                "changed PT06M profile")

    def propose_text(self, question, limit):
        reading = understand(self._profile.grammar, question)
        q = reading.result
        result = UNKNOWN
        if q and q.world and q.action == "ask":
            result = self._profile.model.answer(q)
            if result is None:
                result = _QUESTIONS[q.kind].format(key=q.key, world=q.world)
                require(parse(result) == q, "lossy question relay")
        return _receipt(result, question, limit)

    def refine_text(self, question, own, peers, limit):
        text = own[0]
        if (own == (UNKNOWN, True) and len(peers) == 1 and peers[0][1]
                and understand(self._profile.grammar, question).source == "unknown"):
            try:
                q = parse(peers[0][0])
                words = tokens(question)
                if (q.action == "ask" and words[-1] == "?" and q.key != q.world
                        and all(words.count(w.lower()) == 1 for w in (q.key, q.world))):
                    text = self._profile.model.answer(q) or UNKNOWN
            except ValueError:
                # A peer's unknown answer or unsupported request is inert.
                pass
        prefix = "\n".join([question, own[0], *(msg for msg, _ in peers)])
        return _receipt(text, prefix, limit)
