"""Full-capacity test with distinct destinations for every cross-world pair."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from vibeweights.lesson_chat import Classroom
from trial_lesson04 import cold

NAMES = "Ada Bela Cleo Doro Enno Finn Greta Hedi Ilse Jona Kuno Luna Mats Nora Oskar Paula".split()
SIGNS = "Anker Baum Clown Drache Eule Feder Glas Herz Igel Juwel Krone Löwe Maus Nuss Ozean Pilz".split()
CITIES = "Aachen Bremen Coburg Dresden Essen Fulda Goslar Hamburg Innsbruck Jena Kassel Lübeck Münster Neuss Oldenburg Potsdam".split()
WORLDS = ("Hafen", "Wald", "Berg")


def require(ok, label):
    if not ok:
        raise ValueError(label)


def probe(reverse):
    chat = Classroom()
    lessons = []
    for world, delta_sign, delta_route in (("Hafen", 0, 0), ("Wald", 3, 5)):
        for i in range(16):
            symbol = SIGNS[(i + delta_sign) % 16]
            place = CITIES[(i + delta_route) % 16]
            lessons.extend((f"In {world} trägt Paket {NAMES[i]} das Zeichen {symbol}.",
                            f"Pakete mit {SIGNS[i]} gehen in {world} nach {place}."))

    def teach(line):
        require("Ja/Nein" in chat.reply(line), "confirmation request")
        require(chat.reply("Ja") in ("Gelernt.", "Widerrufen."), "confirmed update")

    for lesson in (reversed(lessons) if reverse else lessons):
        teach(lesson)
    initial = chat.model.dumps()
    require(len(chat.model.keys) == 64, "capacity")
    try:
        chat.reply("In Berg trägt Paket Rudi das Zeichen Vogel.")
    except ValueError as exc:
        require("64" in str(exc), "capacity error")
    else:
        raise ValueError("unexpected 65th address")
    require(chat.pending is None and chat.model.dumps() == initial, "no partial update")
    questions = [f"Wohin geht Paket {name} in {world}?" for name in NAMES for world in WORLDS]
    oracle = [value for i in range(16) for value in (CITIES[i], CITIES[(i+8) % 16], "Unbekannt.")]
    require(all(oracle[i] != oracle[i+1] for i in range(0, 48, 3)), "opposition")
    stages = {}

    def check(stage, data, first):
        target = [first, *oracle[1:]]
        actual = cold(data, questions)
        require(len(actual) == 48 and actual == target, stage)
        stages[stage] = dict(pairs=sum(actual[i:i+2] == target[i:i+2] for i in range(0, 48, 3)),
                             empty_world=actual[2::3].count("Unbekannt."),
                             changed_from_initial=sum(a != b for a, b in zip(actual, oracle, strict=True)))
    check("learned", initial, CITIES[0])
    teach("Korrektur: In Hafen gehen Pakete mit Anker nach Rostock.")
    check("corrected", chat.model.dumps(), "Rostock")
    teach("Vergiss das Ziel für Anker in Hafen.")
    check("withdrawn", chat.model.dumps(), "Unbekannt.")
    teach("In Hafen gehen Pakete mit Anker nach Weimar.")
    check("reused", chat.model.dumps(), "Weimar")
    return stages


def run():
    return {"forwards": probe(False), "reverse": probe(True), "worlds": list(WORLDS),
            "addresses": 64, "cold_processes": 8, "admission": False}


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, indent=2))
