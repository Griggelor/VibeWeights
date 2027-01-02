"""Privater Prüfer für N64. A bis F sind die Eingaben von links nach rechts.

1 bedeutet vorhanden, aktiv bzw. rot. Ein Pfad benötigt alle benannten Schalter. Nur ausgewählte Beobachtungen gehen an den
Schüler. IDs, Texte, Familien, Prüfmenge und Regel bleiben beim Versuchsleiter.
"""
from functools import partial
from random import Random

__all__ = ["cases"]


def _learn():
    return {
        "stimmen": (
            ("Rat A–E hat eine Mehrheit.",
             lambda a, b, c, d, e, f: a + b + c + d + e >= 3),
            ("Rat A–D stimmt weder einstimmig noch unentschieden.",
             lambda a, b, c, d, e, f: a + b + c + d in (1, 3)),
            ("Rat A–F hat genau drei Ja-Stimmen.",
             lambda a, b, c, d, e, f: a + b + c + d + e + f == 3),
            ("Rat B–F hat eine oder zwei Ja-Stimmen.",
             lambda a, b, c, d, e, f: b + c + d + e + f in (1, 2)),
        ),
        "waage": (
            ("Lasten A,B,C wiegen 2,1,1. Gesamtgewicht genau 2.",
             lambda a, b, c, d, e, f: 2 * a + b + c == 2),
            ("Lasten B,C,D,E wiegen 2,2,1,1. Gesamtgewicht mindestens 4.",
             lambda a, b, c, d, e, f: 2 * b + 2 * c + d + e >= 4),
            ("Lasten A,C,D,E,F wiegen 3,2,1,1,1. Gesamtgewicht mindestens 4.",
             lambda a, b, c, d, e, f: 3 * a + 2 * c + d + e + f >= 4),
            ("Lasten A–F wiegen 2,2,2,1,1,1. Gesamtgewicht 4 oder 5.",
             lambda a, b, c, d, e, f: 2 * (a + b + c) + d + e + f in (4, 5)),
        ),
        "spiegel": (
            ("AB oder CD weichen ab und die Warnleuchte E ist aktiv.",
             lambda a, b, c, d, e, f: e and (a != b or c != d)),
            ("AB, CD, EF haben genau eine Abweichung.",
             lambda a, b, c, d, e, f: (a != b) + (c != d) + (e != f) == 1),
            ("AB, CD, EF haben eine ungerade Anzahl Abweichungen.",
             lambda a, b, c, d, e, f: a ^ b ^ c ^ d ^ e ^ f),
            ("A stimmt mit genau einer der vier Anzeigen B,C,D,E überein.",
             lambda a, b, c, d, e, f: (a == b) + (a == c) + (a == d) + (a == e) == 1),
        ),
        "weiche": (
            ("Bei A zählt B, sonst müssen B und C oder C und D an sein.",
             lambda a, b, c, d, e, f: b if a else c and (b or d)),
            ("Bei C müssen A und B an sein, sonst D und E.",
             lambda a, b, c, d, e, f: a and b if c else d and e),
            ("Bei F zählt die Mehrheit A–C, sonst D.",
             lambda a, b, c, d, e, f: a + b + c >= 2 if f else d),
            ("Bei D muss genau eines von A–C an sein, sonst E und F.",
             lambda a, b, c, d, e, f: a + b + c == 1 if d else e and f),
        ),
        "stromkreis": (
            ("Der Pfad AB oder der Pfad CDE ist geschlossen.",
             lambda a, b, c, d, e, f: a * b or c * d * e),
            ("Mindestens einer der Pfade AB, CD, EF ist geschlossen.",
             lambda a, b, c, d, e, f: a * b or c * d or e * f),
            ("A ist geschlossen und mindestens zwei aus B–D sind geschlossen.",
             lambda a, b, c, d, e, f: a and b + c + d >= 2),
            ("A überbrückt die beiden parallel geschalteten Pfade BC und DE. Strom fließt.",
             lambda a, b, c, d, e, f: a or b * c or d * e),
        ),
        "takt": (
            ("A–D wechseln genau einmal den Zustand.",
             lambda a, b, c, d, e, f: (a != b) + (b != c) + (c != d) == 1),
            ("B–F wechseln genau zweimal den Zustand.",
             lambda a, b, c, d, e, f: (b != c) + (c != d) + (d != e) + (e != f) == 2),
            ("A–F wechseln mindestens dreimal den Zustand.",
             lambda a, b, c, d, e, f: (a != b) + (b != c) + (c != d) + (d != e) + (e != f) >= 3),
            ("A–E enthalten zwei aufeinanderfolgende Einsen.",
             lambda a, b, c, d, e, f: a * b or b * c or c * d or d * e),
        ),
    }


def _test():
    return {
        "turnier": (
            ("Team AB und Team CDE liegen höchstens einen Punkt auseinander.",
             lambda a, b, c, d, e, f: abs(a + b - c - d - e) <= 1),
            ("Team ABC führt genau einen Punkt vor DEF.",
             lambda a, b, c, d, e, f: a + b + c - d - e - f == 1),
            ("Teams AB und CD haben beide Punkte und liegen nicht gleichauf.",
             lambda a, b, c, d, e, f: a + b and c + d and (a + b != c + d)),
            ("Team ABC gewinnt gegen DE. Bei Gleichstand gewinnt ABC nur mit A und F.",
             lambda a, b, c, d, e, f: a + b + c > d + e or (a + b + c == d + e and a and f)),
        ),
        "tribuene": (
            ("In der Reihe A–D sitzt mindestens eine Person allein zwischen zwei freien Plätzen.",
             lambda a, b, c, d, e, f: not a and b and (not c) or (not b and c and (not d))),
            ("Die Reihe A–E enthält eine Lücke zwischen zwei besetzten Plätzen.",
             lambda a, b, c, d, e, f: a * (1 - b) * c or b * (1 - c) * d or c * (1 - d) * e),
            ("In der Reihe A–F gibt es genau zwei zusammenhängende Gruppen besetzter Plätze.",
             lambda a, b, c, d, e, f: a + (1 - a) * b + (1 - b) * c + (1 - c) * d + (1 - d) * e + (1 - e) * f == 2),
            ("Im Kreis A–F gibt es drei aufeinanderfolgende besetzte Plätze.",
             lambda a, b, c, d, e, f: a * b * c or b * c * d or c * d * e or d * e * f or e * f * a or f * a * b),
        ),
        "dienstplan": (
            ("Sind A und B beide da, reicht C. Sonst müssen D und E da sein.",
             lambda a, b, c, d, e, f: c if a * b else d * e),
            ("Sind A und B verschieden besetzt, zählt C. Sonst reicht D oder E.",
             lambda a, b, c, d, e, f: c if a != b else d or e),
            ("Bei Mehrheit A–C zählt D, sonst müssen E und F verschieden besetzt sein.",
             lambda a, b, c, d, e, f: d if a + b + c >= 2 else e != f),
            ("Bei genau zwei Anwesenden aus A–D zählt E, sonst F.",
             lambda a, b, c, d, e, f: e if a + b + c + d == 2 else f),
        ),
        "werkstatt": (
            ("AB und BC sind Baupläne. Genau einer ist vollständig oder Ersatz D ist da.",
             lambda a, b, c, d, e, f: a * b != b * c or d),
            ("AB, BC, CD und DE sind Baupläne. Genau einer ist vollständig.",
             lambda a, b, c, d, e, f: a * b + b * c + c * d + d * e == 1),
            ("AB, AC, DE und DF sind Baupläne. Mindestens zwei sind vollständig.",
             lambda a, b, c, d, e, f: a * b + a * c + d * e + d * f >= 2),
            ("AB, CD und EF sind Baupläne. Genau einer ist vollständig.",
             lambda a, b, c, d, e, f: a * b + c * d + e * f == 1),
        ),
        "farben": (
            ("Unter A,B,C ist die Zahl roter Felder ungerade.",
             lambda a, b, c, d, e, f: a ^ b ^ c),
            ("Unter B–F ist die Zahl roter Felder durch drei teilbar.",
             lambda a, b, c, d, e, f: (b + c + d + e + f) % 3 == 0),
            ("Unter A–F bleibt beim Bilden roter Dreiergruppen ein Feld übrig.",
             lambda a, b, c, d, e, f: (a + b + c + d + e + f) % 3 == 1),
            ("Unter A–F ist die Zahl roter Felder eine Primzahl.",
             lambda a, b, c, d, e, f: a + b + c + d + e + f in (2, 3, 5)),
        ),
        "lieferung": (
            ("Bestellungen A,B sind jeweils durch Vorrat C,D gedeckt. Bei Doppelbestellung muss zusätzlich Reserve E vorhanden sein.",
             lambda a, b, c, d, e, f: a * b <= e and a <= c and (b <= d)),
            ("Bei Bestellung A braucht es B und C, bei Bestellung D braucht es E. Alle Anforderungen sind erfüllt.",
             lambda a, b, c, d, e, f: a <= b * c and d <= e),
            ("Bestellungen A,B,C erfordern jeweils D,E,F. Mindestens eine Bestellung bleibt offen, aber A fehlt nichts.",
             lambda a, b, c, d, e, f: a <= d and (b > e or c > f)),
            ("Bestellungen A,B,C benötigen jeweils DE, EF, FD. Alle Bestellungen sind gedeckt.",
             lambda a, b, c, d, e, f: a <= d * e and b <= e * f and (c <= f * d)),
        ),
    }


def _truth(rule, x):
    if not isinstance(x, str) or len(x) != 6 or set(x) - {"0", "1"}:
        raise ValueError("Sechs Binärstellen erwartet")
    return int(rule(*map(int, x)))


def cases(part):
    if part not in ("learn", "test"):
        raise ValueError("learn oder test erwartet")
    families = _learn() if part == "learn" else _test()
    words = [f"{i:06b}" for i in range(64)]
    # Erster Seed ab 64000 mit je 14–18 Einsen pro Bit und mindestens
    # sieben Fällen jeder Klasse pro Regel und Hälfte, ohne Schülerdaten.
    Random(64809).shuffle(words)
    return [
        (f"{family}{i}", family, description, words[:32], words[32:], partial(_truth, rule))
        for family, rules in families.items()
        for i, (description, rule) in enumerate(rules, 1)
    ]
