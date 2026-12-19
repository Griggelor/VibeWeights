"""Model-free episode through the real Application and its persistent journal."""
import pytest

from vibeweights.abi import ContractError
from vibeweights.application import Application
from vibeweights.memory_chat import MemoryChat
from vibeweights.paths import project_root


def test_episode_clarification_correction_and_restart(tmp_path):
    path = tmp_path / "episode.sqlite"

    def connect():
        return Application(project_root(), journal_path=path, dialogue_owner="alice")

    with connect() as app:
        chat = MemoryChat(app, "nord", "episode")
        for utterance in ("Die Farbe von Luma ist rot.", "Der Standort von Luma ist Bonn.",
                          "Die Farbe von Orvo ist blau."):
            assert "Ja/Nein" in chat.reply(utterance)
            assert "übernommen" in chat.reply("Ja")
        assert chat.reply("Welche Farbe hat Luma?") == "rot"
        assert chat.reply("Was für ein schöner Tag!")  # distraction
        assert chat.reply("Wo ist Orvo?") == "Unbekannt."
        before = app.journal.db.execute("SELECT COUNT(*) FROM turns").fetchone()[0]
        prompt = chat.reply("Welche Farbe hat sie?")
        assert "Luma" in prompt and "Orvo" in prompt
        assert "Objektnamen" in chat.reply("Ja")
        assert "Objektnamen" in chat.reply("sie")
        assert app.journal.db.execute("SELECT COUNT(*) FROM turns").fetchone()[0] == before
        assert chat.reply("Luma") == "rot"

        assert "Welches Objekt" in chat.reply("Korrektur: Die Farbe von ihr ist grün.")
        prompt = chat.reply("Luma")
        assert "rot" in prompt and "grün" in prompt and "Ja/Nein" in prompt
        assert chat.reply("Nein") == "Nicht übernommen."
        assert chat.reply("Welche Farbe hat Luma?") == "rot"
        chat.reply("Die Farbe von ihr ist grün.")
        chat.reply("Luma")
        assert "übernommen" in chat.reply("Ja")
        assert chat.reply("Welche Farbe hat Luma?") == "grün"
        assert chat.reply("Welche Farbe hat Orvo?") == "blau"
        assert "eindeutigen Objektnamen" in chat.reply("Die Farbe von er ist gelb.")
        assert "eindeutigen Wert" in chat.reply("Die Farbe von Luma ist sie.")

        other = MemoryChat(app, "sued", "other")
        assert other.reply("Welche Farbe hat Luma?") == "Unbekannt."
        assert "Welches Objekt" in other.reply("Wo ist er?")
        assert other.reply("Luma") == "Unbekannt."
        assert "Welches Objekt" in chat.reply("Wo ist er?")
        assert "abgebrochen" in chat.reply("Abbruch")
        assert chat.reply("Wo ist Luma?") == "Bonn"

        # Two independent chats compete for the same current revision.
        competitor = MemoryChat(app, "nord", "concurrent")
        chat.reply("Die Farbe von Luma ist gelb.")
        competitor.reply("Die Farbe von Luma ist weiß.")
        competitor.reply("Ja")
        with pytest.raises(ContractError):
            chat.reply("Ja")
        assert chat.reply("Welche Farbe hat Luma?") == "weiß"

    with connect() as app:
        fresh = MemoryChat(app, "nord", "restart")
        assert fresh.reply("Welche Farbe hat Luma?") == "weiß"
        assert fresh.reply("Welche Farbe hat Orvo?") == "blau"
        assert fresh.reply("Wo ist Luma?") == "Bonn"
        assert "Welches Objekt" in fresh.reply("Wo ist sie?")
        assert fresh.reply("Orvo") == "Unbekannt."
        assert MemoryChat(app, "sued", "restart2").reply("Welche Farbe hat Luma?") == "Unbekannt."


def test_clarification_is_not_a_confirmation(tmp_path):
    with Application(project_root(), journal_path=tmp_path / "db", dialogue_owner="alice") as app:
        chat = MemoryChat(app, "welt", "dialog")
        assert "Welches Objekt" in chat.reply("Die Farbe von ihm ist rot.")
        for text in ("Ja", "Nein", "ihr", "Luma und Orvo"):
            assert "Objektnamen" in chat.reply(text)
        assert "Ja/Nein" in chat.reply("Luma")
        assert chat.reply("Nein") == "Nicht übernommen."
        assert chat.reply("Welche Farbe hat Luma?") == "Unbekannt."
