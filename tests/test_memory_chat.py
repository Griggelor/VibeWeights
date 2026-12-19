import pytest
from vibeweights.application import Application
from vibeweights.abi import ContractError
from vibeweights.memory_chat import MemoryChat
from vibeweights.paths import project_root


def test_reopen_scope_and_context(tmp_path):
    path = tmp_path / "chat.sqlite"
    def connect():
        return Application(project_root(), journal_path=path, dialogue_owner="alice")
    with connect() as app:
        chat = MemoryChat(app, "north-fiction", "first")
        assert "Objekt" in chat.reply("Und die Farbe?")
        assert "Ja/Nein" in chat.reply("Die Farbe von Luma ist rot.")
        chat.reply("Ja")
        chat.reply("Der Standort von Luma ist Bonn.")
        chat.reply("Ja")
        assert chat.reply("Und die Farbe?") == "rot"
        chat.reply("Jetzt Farbe: blau")
        chat.reply("Nein")
        assert chat.reply("Welche Farbe hat Luma?") == "rot"
    with connect() as app:
        chat = MemoryChat(app, "north-fiction", "second")
        assert "Objekt" in chat.reply("Und die Farbe?")
        assert chat.reply("Wo ist Luma?") == "Bonn"
        chat.reply("Jetzt Farbe: blau")
        chat.reply("Ja")
        assert chat.reply("Und die Farbe?") == "blau"
        assert chat.reply("Und der Standort?") == "Bonn"
        other = MemoryChat(app, "south-fiction", "other")
        assert other.reply("Welche Farbe hat Luma?") == "Unbekannt."
    with connect() as app:
        chat = MemoryChat(app, "north-fiction", "third")
        assert chat.reply("Welche Farbe hat Luma?") == "blau"
        assert chat.reply("Welche Farbe hat Nera?") == "Unbekannt."


def test_stale_confirmation(tmp_path):
    with Application(project_root(), journal_path=tmp_path / "db", dialogue_owner="alice") as app:
        a, b = [MemoryChat(app, "north-fiction", s) for s in ("first", "second")]
        a.reply("Die Farbe von Luma ist rot.")
        b.reply("Die Farbe von Luma ist blau.")
        b.reply("Ja")
        with pytest.raises(ContractError):
            a.reply("Ja")
        assert a.reply("Welche Farbe hat Luma?") == "blau"
