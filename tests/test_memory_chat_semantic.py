import json

import pytest

from vibeweights.abi import ContractError
from vibeweights.application import Application
from vibeweights.bootstrap import BootstrapExpert, BootstrapSpec
from vibeweights.memory_chat import MemoryChat
from vibeweights.paths import project_root


def test_semantic_proposals_share_journal_and_require_confirmation(tmp_path, monkeypatch):
    results = {
        "Luma trägt heute Rot.": {"subject": "Luma", "relation": "Farbe", "value": "rot"},
        "Luma ist nun blau.": {"subject": "Luma", "relation": "Farbe", "value": "blau"},
        "Luma ist jetzt grün.": {"subject": "Luma", "relation": "Farbe", "value": "grün"},
        "Luma wirkt groß.": {"subject": "Luma", "relation": "Größe", "value": "groß"},
    }

    def propose(self, payload):
        request = json.loads(payload)
        assert request["mode"] == "propose"
        return dict(expert=self.spec.id, model=self.spec.model, origin="PRETRAINED",
                    transport="LOCAL_TEXT", verified=False,
                    proposal=json.dumps(results[request["utterance"]], ensure_ascii=False))

    monkeypatch.setattr(BootstrapExpert, "propose", propose)
    teacher = BootstrapExpert(BootstrapSpec("fixture", "fixture"))
    path = tmp_path / "chat.sqlite"

    def connect():
        return Application(project_root(), journal_path=path, dialogue_owner="alice",
                           dialogue_teacher=teacher, allow_dialogue_text=True)

    with connect() as app:
        chat = MemoryChat(app, "nord", "eins", semantic=True)
        prompt = chat.reply("Sprache: Luma trägt heute Rot.")
        for field in ("alice", "nord", "Luma", "Farbe", "rot", "Ja/Nein"):
            assert field in prompt
        assert "zuerst" in chat.reply("Welche Farbe hat Luma?")
        chat.reply("Nein")
        assert chat.reply("Welche Farbe hat Luma?") == "Unbekannt."
        chat.reply("Sprache: Luma trägt heute Rot.")
        chat.reply("Ja")
        assert chat.reply("Welche Farbe hat Luma?") == "rot"
        chat.reply("Sprache: Luma ist nun blau.")
        chat.reply("Ja")
        assert chat.reply("Und die Farbe?") == "blau"
        assert "Keine eindeutige" in chat.reply("Sprache: Luma wirkt groß.")
        other = MemoryChat(app, "sued", "zwei", semantic=True)
        assert other.reply("Welche Farbe hat Luma?") == "Unbekannt."
        a = MemoryChat(app, "nord", "drei", semantic=True)
        b = MemoryChat(app, "nord", "vier")
        a.reply("Sprache: Luma ist jetzt grün.")
        b.reply("Die Farbe von Luma ist gelb.")
        b.reply("Ja")
        with pytest.raises(ContractError):
            a.reply("Ja")
    with connect() as app:
        chat = MemoryChat(app, "nord", "fuenf", semantic=True)
        assert chat.reply("Und die Farbe?").startswith("Welches Objekt")
        assert chat.reply("Welche Farbe hat Luma?") == "gelb"


def test_semantic_is_opt_in(tmp_path):
    with Application(project_root(), journal_path=tmp_path / "db", dialogue_owner="alice") as app:
        chat = MemoryChat(app, "nord", "eins")
        assert "nicht aktiviert" in chat.reply("Sprache: Luma ist rot.")
        assert chat.reply("Welche Farbe hat Luma?") == "Unbekannt."


def test_unmentioned_object_filtered(tmp_path, monkeypatch):
    teacher = BootstrapExpert(BootstrapSpec("fixture", "fixture"))
    def propose(payload):
        return dict(expert="fixture", model="fixture", origin="PRETRAINED",
                    transport="LOCAL_TEXT", verified=False,
                    proposal=json.dumps(dict(subject="Luma", relation="Farbe", value="rot")))
    monkeypatch.setattr(teacher, "propose", propose)
    with Application(project_root(), journal_path=tmp_path / "db", dialogue_owner="alice",
                     dialogue_teacher=teacher, allow_dialogue_text=True) as app:
        chat = MemoryChat(app, "nord", "eins", semantic=True)
        assert "Keine eindeutige" in chat.reply("Sprache: Lumax ist rot.")
        assert "Keine eindeutige" in chat.reply("Sprache: Luma ist blau.")
        assert chat.pending is None
