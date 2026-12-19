"""Synthetic #891 recorded proposals, plus separate host-only regressions."""
from unittest.mock import Mock
import pytest
from vibeweights.memory_chat import MemoryChat


@pytest.mark.parametrize("text,subject,relation,value,accepted", [
    ("Neris leuchtet violett.", "Neris", "Farbe", "violett", True),
    ("Orvo ist gelb lackiert.", "Orvo", "Farbe", "gelb", True),
    ("In Bremen steht jetzt Tavo.", "Tavo", "Standort", "Bremen", True),
    ("Mira befindet sich in Ulm.", "Mira", "Standort", "Ulm", True),
    ("Welche Farbe hat Rilo?", "Rilo", "Farbe", "Farbe", False),
    ("Er steht jetzt in Bonn.", "Er", "Standort", "Bonn", False),
    ("Kora ist rot und Vito ist blau.", "Kora", "Farbe", "rot", False),
    ("Juna wiegt sieben Kilogramm.", None, None, None, False),
    ("Dort steht sie in Rom.", "sie", "Standort", "Rom", False),
    ("Lino ist nicht grün.", "Lino", "Farbe", "grün", False),
    ("Ist Taro rot", "Taro", "Farbe", "rot", False),
    ("Bela ist blau. Vina ist rot.", "Bela", "Farbe", "blau", False),
    ("Die Farbe von Miko ist Farbe.", "Miko", "Farbe", "Farbe", False),
    ("Ari steht in Essen.", "Ari", "Standort", "Essen", True),
])
def test_review_boundary(text, subject, relation, value, accepted):
    app = Mock()
    app.dialogue_mode.access.expert = "alice"
    app.semantic_fact.return_value = dict(
        status="HYPOTHESIS" if subject else "UNKNOWN", expected=None, record=12,
        statement=dict(subject=subject, relation=relation, value=value))
    chat = MemoryChat(app, "nord", "eins", semantic=True)
    reply = chat.reply("Sprache: " + text)
    assert (chat.pending is not None) == accepted
    assert ("Ja/Nein" in reply) == accepted
    if accepted:
        assert chat.reply("Nein") == "Nicht übernommen."
    else:
        chat.reply("Ja")
    assert all(c.kwargs["action"] == "propose" for c in app.semantic_fact.call_args_list)
